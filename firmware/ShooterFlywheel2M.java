package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorEx;
import com.qualcomm.robotcore.hardware.DcMotorSimple;
import com.qualcomm.robotcore.hardware.PIDFCoefficients;
import com.qualcomm.robotcore.hardware.VoltageSensor;
import org.firstinspires.ftc.robotcore.external.navigation.CurrentUnit;

/**
 * Shooter flywheel driven by TWO REV HD Hex motors (REV-41-1291 + UltraPlanetary 3:1) on ONE flywheel.
 * Gear train from the CAD: motor -> 90T -> 60T (1.5:1 speed-up) -> flywheel.
 *
 *   Right trigger (hold) -> spin to the target RPM
 *   A / X / B            -> presets LOW / MID / HIGH
 *   D-pad UP / DOWN      -> target +/- 100 RPM
 *   Left bumper          -> stop (coasts down)
 *   Y                    -> toggle TEST POWER mode (plain power, no PID) - use it first!
 *
 * FIRST: press Y once and spin with the right trigger: both motors must push the flywheel
 * the SAME way. If one fights the other, flip RIGHT_DIR.
 *
 * Maths: max motor speed ~6000 RPM -> flywheel max = 6000 / GEARBOX_RATIO * 1.5 = ~3100 RPM.
 * Presets above ~2800 can never be reached, so keep them below that.
 */
@TeleOp(name = "Shooter Flywheel 2 Motors", group = "Test")
public class ShooterFlywheel2M extends LinearOpMode {

    // ---- Configure these ----
    static final String LEFT_NAME  = "shooterL";
    static final String RIGHT_NAME = "shooterR";
    static final DcMotorSimple.Direction LEFT_DIR  = DcMotorSimple.Direction.FORWARD;
    static final DcMotorSimple.Direction RIGHT_DIR = DcMotorSimple.Direction.REVERSE;

    static final double TICKS_PER_MOTOR_REV = 28.0;     // HD Hex encoder, before the gearbox
    static final double GEARBOX_RATIO = 2.89;           // real ratio of the REV "3:1" cartridge
    static final double GEAR_MOTOR_TURNS_PER_FLY_TURN = 60.0 / 90.0;  // 90T -> 60T: motor turns per flywheel turn
    static final double MOTOR_MAX_RPM = 6000.0;

    static final double PRESET_LOW = 1500, PRESET_MID = 2200, PRESET_HIGH = 2700;   // flywheel RPM
    static final double MAX_FLYWHEEL_RPM = 2900;        // safety cap, below what the motors can do

    // Velocity PIDF (ticks/s). F does most of the work; tune P after F is right.
    static final double KP = 8.0, KI = 0.0, KD = 0.0;
    static final double NOMINAL_VOLTS = 12.0;           // F is scaled by NOMINAL_VOLTS / battery volts
    static final double READY_TOLERANCE = 0.05;         // +-5% of target counts as "at speed"
    // -------------------------

    private DcMotorEx left, right;
    private VoltageSensor battery;
    private double baseF;

    private double rpmToTps(double flyRpm) {
        double motorRpm = flyRpm * GEARBOX_RATIO * GEAR_MOTOR_TURNS_PER_FLY_TURN;
        return motorRpm / 60.0 * TICKS_PER_MOTOR_REV;
    }

    private double tpsToRpm(double tps) {
        return tps / TICKS_PER_MOTOR_REV * 60.0 / (GEARBOX_RATIO * GEAR_MOTOR_TURNS_PER_FLY_TURN);
    }

    private void applyPidf(double volts) {
        double f = baseF * NOMINAL_VOLTS / Math.max(8.0, volts);   // keep the same speed as the battery drops
        PIDFCoefficients c = new PIDFCoefficients(KP, KI, KD, f);
        left.setVelocityPIDFCoefficients(c.p, c.i, c.d, c.f);
        right.setVelocityPIDFCoefficients(c.p, c.i, c.d, c.f);
    }

    @Override
    public void runOpMode() {
        left = hardwareMap.get(DcMotorEx.class, LEFT_NAME);
        right = hardwareMap.get(DcMotorEx.class, RIGHT_NAME);
        battery = hardwareMap.voltageSensor.iterator().next();
        left.setDirection(LEFT_DIR);
        right.setDirection(RIGHT_DIR);

        double maxTps = MOTOR_MAX_RPM / 60.0 * TICKS_PER_MOTOR_REV;   // ~2800 ticks/s
        baseF = 32767.0 / maxTps;                                      // ~11.7

        for (DcMotorEx m : new DcMotorEx[]{left, right}) {
            m.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.FLOAT);   // flywheel coasts down
            m.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
            m.setMode(DcMotor.RunMode.RUN_USING_ENCODER);
        }
        applyPidf(battery.getVoltage());

        double targetRpm = PRESET_MID;
        boolean powerMode = false, yPrev = false, upPrev = false, downPrev = false;
        long readySince = 0;

        telemetry.addLine("Y = test power mode first. Hold RT to spin.");
        telemetry.addData("Max flywheel RPM (theory)", "%.0f", MOTOR_MAX_RPM / GEARBOX_RATIO / GEAR_MOTOR_TURNS_PER_FLY_TURN);
        telemetry.update();

        waitForStart();

        while (opModeIsActive()) {
            if (gamepad1.a) targetRpm = PRESET_LOW;
            if (gamepad1.x) targetRpm = PRESET_MID;
            if (gamepad1.b) targetRpm = PRESET_HIGH;
            if (gamepad1.dpad_up && !upPrev)     targetRpm += 100;
            if (gamepad1.dpad_down && !downPrev) targetRpm -= 100;
            upPrev = gamepad1.dpad_up;
            downPrev = gamepad1.dpad_down;
            targetRpm = Math.max(0, Math.min(MAX_FLYWHEEL_RPM, targetRpm));

            if (gamepad1.y && !yPrev) powerMode = !powerMode;
            yPrev = gamepad1.y;

            double volts = battery.getVoltage();
            applyPidf(volts);

            boolean spin = gamepad1.right_trigger > 0.2 && !gamepad1.left_bumper;
            if (spin) {
                if (powerMode) {
                    left.setPower(1.0);
                    right.setPower(1.0);
                } else {
                    double tps = rpmToTps(targetRpm);
                    left.setVelocity(tps);
                    right.setVelocity(tps);
                }
            } else {
                left.setPower(0);
                right.setPower(0);
            }

            double rpmL = tpsToRpm(Math.abs(left.getVelocity()));
            double rpmR = tpsToRpm(Math.abs(right.getVelocity()));
            double avg = (rpmL + rpmR) / 2.0;

            boolean inBand = spin && !powerMode && targetRpm > 0
                    && Math.abs(avg - targetRpm) <= READY_TOLERANCE * targetRpm;
            if (!inBand) readySince = 0;
            else if (readySince == 0) readySince = System.currentTimeMillis();
            boolean ready = inBand && System.currentTimeMillis() - readySince > 200;

            telemetry.addData("Mode", powerMode ? "TEST POWER (no PID)" : "VELOCITY (PID)");
            telemetry.addData("Spinning", spin);
            telemetry.addData("Target RPM", "%.0f", targetRpm);
            telemetry.addData("Flywheel RPM L / R", "%.0f / %.0f", rpmL, rpmR);
            telemetry.addData("READY TO SHOOT", ready ? "YES" : "no");
            telemetry.addData("Current A L / R", "%.1f / %.1f",
                    left.getCurrent(CurrentUnit.AMPS), right.getCurrent(CurrentUnit.AMPS));
            telemetry.addData("Battery V", "%.1f", volts);
            if (spin && Math.abs(rpmL - rpmR) > 300) {
                telemetry.addLine("!! L and R differ: check motor directions / gears !!");
            }
            if (spin && !powerMode && avg < 0.85 * targetRpm && left.getPower() > 0.95) {
                telemetry.addLine("Target not reachable: lower it (motors at full power)");
            }
            telemetry.update();
        }
        left.setPower(0);
        right.setPower(0);
    }
}
