package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorSimple;
import com.qualcomm.robotcore.util.ElapsedTime;
import com.qualcomm.robotcore.util.Range;

import org.firstinspires.ftc.robotcore.external.hardware.camera.WebcamName;
import org.firstinspires.ftc.robotcore.external.navigation.DistanceUnit;
import org.firstinspires.ftc.vision.VisionPortal;
import org.firstinspires.ftc.vision.apriltag.AprilTagDetection;
import org.firstinspires.ftc.vision.apriltag.AprilTagLibrary;
import org.firstinspires.ftc.vision.apriltag.AprilTagProcessor;

import java.util.List;

/**
 * Turret auto-aim: the Logitech C270 is mounted ON the turret, so the AprilTag bearing
 * seen by the camera is exactly how far the turret still has to turn.
 *
 *   Automatic         -> as soon as a tag is visible the turret follows it (P controller on the bearing)
 *   Hold LEFT BUMPER  -> pause tracking (turret holds still)
 *   Right stick X     -> manual turn, always overrides the tracking
 *   Y                 -> re-zero the encoder (do it with the turret centered!)
 *
 * Soft limits stop the turret at +/-135 deg (printed hard stops are at +/-135.6 deg).
 *
 * FIRST TEST (important): set MAX_POWER = 0.3, hold the tag in front of the camera,
 * move it left/right. If the turret turns AWAY from the tag, flip TRACK_SIGN (+1 <-> -1).
 * Then tune KP: raise it until the turret reacts fast, lower it if it oscillates.
 */
@TeleOp(name = "Turret AprilTag Track", group = "Test")
public class TurretAprilTagTrack extends LinearOpMode {

    // ---- Configure these ----
    static final String MOTOR_NAME  = "turret";
    static final String CAMERA_NAME = "Webcam 1";         // name in the Robot Configuration
    static final DcMotorSimple.Direction MOTOR_DIRECTION = DcMotorSimple.Direction.FORWARD;

    static final double TAG_SIZE_INCH = 4.0;              // printed tag: black square edge = 4 in (101.6 mm)

    // Core Hex: 288 ticks per output-shaft rev. Turret gear: z30 -> z112 (112/30 = 3.733).
    static final double TICKS_PER_MOTOR_REV = 288.0;
    static final double GEAR_RATIO = 112.0 / 30.0;
    static final double LIMIT_DEG = 135.0;

    // Controller
    static final double TRACK_SIGN = -1.0;                // flip if the turret runs away from the tag
    // PID on the tag bearing (degrees). Tune in this order: KP first, then KD, KI last.
    static final double KP = 0.020;                       // power per degree of error
    static final double KI = 0.002;                       // power per (degree * second); removes the last degrees
    static final double KD = 0.0015;                      // power per (degree / second); damps overshoot
    static final double I_ZONE_DEG = 6.0;                 // integrate only when closer than this
    static final double I_MAX = 0.15;                     // max power contribution of the I term
    static final double BEARING_FILTER = 0.5;             // 1.0 = raw camera, smaller = smoother but laggier
    static final double SLEW_PER_SEC = 2.5;               // max power change per second (acceleration limit)
    static final double MIN_POWER = 0.08;                 // overcomes friction of the plain PETG ring
    static final double MAX_POWER = 0.5;                  // lower it for the first test
    static final double DEADBAND_DEG = 1.0;               // inside this the turret holds still
    static final double STICK_DEADZONE = 0.05;
    // -------------------------

    private DcMotor turret;

    // PID state
    private final ElapsedTime loopTimer = new ElapsedTime();
    private final ElapsedTime frameTimer = new ElapsedTime();
    private boolean havePid = false;
    private double filtBearing = 0, prevErr = 0, integral = 0, pidOut = 0, lastRawBearing = Double.NaN;
    private double smoothPower = 0;

    private void resetPid() {
        havePid = false;
        integral = 0;
        pidOut = 0;
        lastRawBearing = Double.NaN;
    }

    private double angleDeg() {
        return turret.getCurrentPosition() / TICKS_PER_MOTOR_REV / GEAR_RATIO * 360.0;
    }

    private void zeroEncoder() {
        turret.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
        turret.setMode(DcMotor.RunMode.RUN_WITHOUT_ENCODER);
    }

    /** Applies power, but refuses to push further past a soft limit. */
    private void drive(double power) {
        double a = angleDeg();
        if ((power > 0 && a >= LIMIT_DEG) || (power < 0 && a <= -LIMIT_DEG)) {
            power = 0;
        }
        turret.setPower(power);
    }

    @Override
    public void runOpMode() {
        turret = hardwareMap.get(DcMotor.class, MOTOR_NAME);
        turret.setDirection(MOTOR_DIRECTION);
        turret.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);
        zeroEncoder();

        // Own tag library: without it, tags that are not in the SDK's built-in game library
        // come back with ftcPose == null (no bearing). Tag size = black square edge.
        AprilTagLibrary.Builder lib = new AprilTagLibrary.Builder();
        for (int id = 0; id <= 10; id++) {
            lib.addTag(id, "Tag " + id, TAG_SIZE_INCH, DistanceUnit.INCH);
        }
        AprilTagProcessor aprilTag = new AprilTagProcessor.Builder()
                .setTagFamily(AprilTagProcessor.TagFamily.TAG_36h11)
                .setTagLibrary(lib.build())
                .build();
        aprilTag.setDecimation(2);                         // faster detection on the C270, small range loss
        VisionPortal portal = new VisionPortal.Builder()
                .setCamera(hardwareMap.get(WebcamName.class, CAMERA_NAME))
                .addProcessor(aprilTag)
                .build();

        telemetry.addLine("Center the turret, press START.");
        telemetry.addLine("Turret follows the tag automatically. LB = pause, right stick X = manual, Y = re-zero.");
        telemetry.update();

        waitForStart();
        loopTimer.reset();
        frameTimer.reset();

        while (opModeIsActive()) {
            if (gamepad1.y) {
                zeroEncoder();
            }

            // Find the tag to follow (closest match with pose data)
            AprilTagDetection target = null;
            List<AprilTagDetection> detections = aprilTag.getDetections();
            for (AprilTagDetection d : detections) {
                if (d.ftcPose == null) continue;
                if (target == null || d.ftcPose.range < target.ftcPose.range) target = d;
            }

            double loopDt = Math.max(1e-3, loopTimer.seconds());
            loopTimer.reset();

            double stick = gamepad1.right_stick_x;
            double wanted = 0;                              // power we WANT this loop (before smoothing)
            String mode;

            if (Math.abs(stick) > STICK_DEADZONE) {
                wanted = stick * MAX_POWER;                 // manual always wins
                resetPid();
                mode = "MANUAL";
            } else if (!gamepad1.left_bumper && target != null) {   // tracking is ON by default
                // ftcPose.bearing > 0 means the tag is to the LEFT of the camera axis
                double raw = target.ftcPose.bearing;
                if (!havePid) {                              // first frame after the tag appears
                    filtBearing = raw;
                    prevErr = raw;
                    integral = 0;
                    pidOut = 0;
                    frameTimer.reset();
                    havePid = true;
                } else if (raw != lastRawBearing) {          // a NEW camera frame (value changed)
                    double dt = Math.max(1e-3, frameTimer.seconds());
                    frameTimer.reset();
                    filtBearing += BEARING_FILTER * (raw - filtBearing);   // low-pass: smooths camera noise
                    double err = filtBearing;

                    if (Math.abs(err) < I_ZONE_DEG) {        // integrate only close to the target
                        integral += err * dt;
                        integral = Range.clip(integral, -I_MAX / Math.max(KI, 1e-9), I_MAX / Math.max(KI, 1e-9));
                    } else {
                        integral = 0;                        // anti-windup far from the target
                    }
                    double deriv = (err - prevErr) / dt;     // deg/s
                    prevErr = err;

                    pidOut = KP * err + KI * integral + KD * deriv;
                }
                lastRawBearing = raw;

                if (Math.abs(filtBearing) > DEADBAND_DEG) {
                    double p = TRACK_SIGN * pidOut;
                    p += Math.signum(p) * MIN_POWER;         // friction feed-forward for the PETG ring
                    wanted = Range.clip(p, -MAX_POWER, MAX_POWER);
                } else {
                    integral = 0;                            // inside the deadband: hold still
                }
                mode = "TRACKING";
            } else if (gamepad1.left_bumper) {
                resetPid();
                mode = "PAUSED (LB held)";
            } else {
                resetPid();
                mode = "searching: no tag seen";
            }

            // Smooth: limit how fast the power may change (acceleration limit) -> no jerks
            double maxStep = SLEW_PER_SEC * loopDt;
            smoothPower += Range.clip(wanted - smoothPower, -maxStep, maxStep);
            drive(smoothPower);

            telemetry.addData("Mode", mode);
            if (target != null) {
                telemetry.addData("Tag bearing (deg)", "%.1f", target.ftcPose.bearing);
                telemetry.addData("Tag range (mm)", "%.0f", target.ftcPose.range * 25.4);
            }
            telemetry.addData("Power", "%.2f", turret.getPower());
            telemetry.addData("Turret angle (deg)", "%.1f", angleDeg());
            if (Math.abs(angleDeg()) >= LIMIT_DEG) telemetry.addLine("!! SOFT LIMIT REACHED !!");
            telemetry.update();
        }
        turret.setPower(0);
        portal.close();
    }
}
