package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorEx;
import com.qualcomm.robotcore.hardware.DcMotorSimple;

/**
 * Shooter flywheel: two REV HD Hex motors (REV-41-1291 + UltraPlanetary 3:1, REV-41-1600) spin ONE flywheel.
 *
 *   Right trigger (hold) -> flywheel spins at the target speed (both motors together)
 *   A                    -> preset LOW   (close shot)
 *   X                    -> preset MID
 *   B                    -> preset HIGH  (far shot)
 *   D-pad UP / DOWN      -> target speed +/- 100 RPM
 *   Left bumper          -> emergency stop (power 0, coasts down)
 *
 * IMPORTANT first test: set TEST_POWER_MODE = true. Motors then run on plain power (no PID)
 * at SPIN_POWER. Check both motors push the flywheel the SAME direction before using velocity mode.
 * The two motors face each other, so one of them normally needs REVERSE.
 */
@TeleOp(name = "Shooter 2x HD Hex", group = "Test")
public class ShooterTest extends LinearOpMode {

    // ---- Configure these ----
    static final String LEFT_NAME  = "shooterL";   // names in the Robot Configuration
    static final String RIGHT_NAME = "shooterR";
    static final DcMotorSimple.Direction LEFT_DIR  = DcMotorSimple.Direction.FORWARD;
    static final DcMotorSimple.Direction RIGHT_DIR = DcMotorSimple.Direction.REVERSE;  // mirrored

    static final boolean TEST_POWER_MODE = true;   // true = first test, plain power
    static final double  SPIN_POWER = 0.4;         // used in TEST_POWER_MODE

    // HD Hex encoder = 28 ticks per MOTOR-shaft revolution (before the gearbox).
    static final double TICKS_PER_MOTOR_REV = 28.0;
    static final double GEARBOX_RATIO = 3.0;       // UltraPlanetary 3:1
    static final double EXTRA_RATIO = 1.0;         // gears from gearbox output to flywheel (motor turns / flywheel turns); set from CAD
    // Motor shaft turns = GEARBOX_RATIO * EXTRA_RATIO per flywheel turn.

    static final double MAX_FLYWHEEL_RPM = 4500;   // safety cap
    static final double PRESET_LOW = 1500, PRESET_MID = 2500, PRESET_HIGH = 3500;  // flywheel RPM
    // -------------------------

    private DcMotorEx left, right;
    private double targetRpm = PRESET_MID;

    /** flywheel RPM -> encoder ticks per second on the motor shaft */
    private double rpmToTicksPerSec(double flywheelRpm) {
        double motorRpm = flywheelRpm * GEARBOX_RATIO * EXTRA_RATIO;
        return motorRpm / 60.0 * TICKS_PER_MOTOR_REV;
    }

    private double ticksPerSecToRpm(double tps) {
        return tps / TICKS_PER_MOTOR_REV * 60.0 / (GEARBOX_RATIO * EXTRA_RATIO);
    }

    @Override
    public void runOpMode() {
        left = hardwareMap.get(DcMotorEx.class, LEFT_NAME);
        right = hardwareMap.get(DcMotorEx.class, RIGHT_NAME);
        left.setDirection(LEFT_DIR);
        right.setDirection(RIGHT_DIR);

        for (DcMotorEx m : new DcMotorEx[]{left, right}) {
            m.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.FLOAT);   // flywheel coasts, no hard braking
            m.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
            m.setMode(TEST_POWER_MODE ? DcMotor.RunMode.RUN_WITHOUT_ENCODER
                                      : DcMotor.RunMode.RUN_USING_ENCODER);
        }

        telemetry.addLine(TEST_POWER_MODE ? "MODE: TEST POWER (no PID)" : "MODE: VELOCITY (PID)");
        telemetry.addLine("Hold right trigger to spin. Left bumper = stop.");
        telemetry.update();

        waitForStart();

        boolean upPrev = false, downPrev = false;
        while (opModeIsActive()) {
            // preset / adjust target
            if (gamepad1.a) targetRpm = PRESET_LOW;
            if (gamepad1.x) targetRpm = PRESET_MID;
            if (gamepad1.b) targetRpm = PRESET_HIGH;
            if (gamepad1.dpad_up && !upPrev)     targetRpm += 100;
            if (gamepad1.dpad_down && !downPrev) targetRpm -= 100;
            upPrev = gamepad1.dpad_up;
            downPrev = gamepad1.dpad_down;
            targetRpm = Math.max(0, Math.min(MAX_FLYWHEEL_RPM, targetRpm));

            boolean spin = gamepad1.right_trigger > 0.2 && !gamepad1.left_bumper;
            if (spin) {
                if (TEST_POWER_MODE) {
                    left.setPower(SPIN_POWER);
                    right.setPower(SPIN_POWER);
                } else {
                    double tps = rpmToTicksPerSec(targetRpm);
                    left.setVelocity(tps);
                    right.setVelocity(tps);
                }
            } else {
                left.setPower(0);
                right.setPower(0);
            }

            double rpmL = ticksPerSecToRpm(Math.abs(left.getVelocity()));
            double rpmR = ticksPerSecToRpm(Math.abs(right.getVelocity()));
            telemetry.addData("Spinning", spin);
            telemetry.addData("Target RPM", "%.0f", targetRpm);
            telemetry.addData("Flywheel RPM L / R", "%.0f / %.0f", rpmL, rpmR);
            telemetry.addData("Current A L / R", "%.1f / %.1f",
                    left.getCurrent(org.firstinspires.ftc.robotcore.external.navigation.CurrentUnit.AMPS),
                    right.getCurrent(org.firstinspires.ftc.robotcore.external.navigation.CurrentUnit.AMPS));
            if (spin && Math.abs(rpmL - rpmR) > 300) {
                telemetry.addLine("!! L and R speeds differ: check motor directions / gears !!");
            }
            telemetry.update();
        }
        left.setPower(0);
        right.setPower(0);
    }
}
