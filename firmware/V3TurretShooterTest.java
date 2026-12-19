package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorEx;
import com.qualcomm.robotcore.hardware.DcMotorSimple;

/**
 * Pulsar V3 bench test: passive 360-degree turret (variant A, docs/robot-v3-plan-RU.md section 7).
 * Both motors are on the chassis:
 *   "turret"  - goBILDA 5203 1150 rpm, pinion B 14T -> yaw gear Y 100T (7.14:1). Turns forever, no soft limits.
 *   "shooter" - goBILDA 5203 1150 rpm, pinion A 42T -> shooter ring S 100T -> turret pinion C 14T (motor x 3)
 *               -> crossed helical pair on the turret (SHOOTER_OUT_RATIO) -> flywheel.
 * The flywheel speed depends on the turret speed (software differential):
 *   C_rpm = A_rpm * zA/zC - TURRET_SIGN * turret_rpm * zS/zC
 * so the shooter command adds the turret term back. Check TURRET_SIGN on the bench: spin the turret with the
 * shooter motor held still; if the flywheel turns forward, TURRET_SIGN = -1.
 *
 * Controls (gamepad 1):
 *   right stick X  - turret power (full stick = 100 %)
 *   right bumper   - shooter on (target FLYWHEEL_RPM), left bumper - shooter off
 *   dpad up/down   - target flywheel rpm +/- 100
 *   A (hold)       - feed: lift motor "lift" pushes balls up into the turret tube
 *   B (hold)       - intake motor "intake" on
 *   Y              - turret encoder zero (align the turret mark with the chassis mark first)
 * Not tested on hardware: ratios come from CAD, directions and TURRET_SIGN must be checked.
 */
@TeleOp(name = "V3 Turret + Shooter Test", group = "Test")
public class V3TurretShooterTest extends LinearOpMode {

    // ---- gear data (cad/tools/v3_calc.py) ----
    static final double Z_A = 42, Z_S = 100, Z_C = 14, Z_B = 14, Z_Y = 100;
    static final double SHOOTER_OUT_RATIO = 1.0;      // flywheel rpm / C rpm (crossed helical pair on the turret)
    static final double TICKS_PER_REV_1150 = 145.1;   // goBILDA 5203-2402-0005, output shaft
    static final double TURRET_SIGN = 1.0;            // check on the bench (see above)
    // ---- tuning ----
    static double flywheelRpm = 2900;                  // ~16 m/s tip on a 104 mm wheel; tune on the field
    static final double FEED_POWER = 1.0, INTAKE_POWER = 1.0, DEADZONE = 0.05;

    private DcMotorEx turret, shooter;
    private DcMotor lift, intake;

    private double turretRpm() {                       // turret (not motor) rpm, from the motor encoder
        return turret.getVelocity() / TICKS_PER_REV_1150 * 60.0 / (Z_Y / Z_B);
    }

    private double turretDeg() {
        double d = turret.getCurrentPosition() / TICKS_PER_REV_1150 / (Z_Y / Z_B) * 360.0;
        return ((d % 360) + 360) % 360;
    }

    /** Shooter motor rpm needed for a flywheel rpm while the turret turns at turretRpm. */
    static double shooterMotorRpm(double flyRpm, double turretRpm) {
        double cRpm = flyRpm / SHOOTER_OUT_RATIO;
        return (cRpm + TURRET_SIGN * turretRpm * Z_S / Z_C) * Z_C / Z_A;
    }

    @Override
    public void runOpMode() {
        turret = hardwareMap.get(DcMotorEx.class, "turret");
        shooter = hardwareMap.get(DcMotorEx.class, "shooter");
        lift = hardwareMap.get(DcMotor.class, "lift");
        intake = hardwareMap.get(DcMotor.class, "intake");
        turret.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);   // holds against the shooter reaction torque
        shooter.setMode(DcMotor.RunMode.RUN_USING_ENCODER);
        shooter.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.FLOAT);
        shooter.setDirection(DcMotorSimple.Direction.FORWARD);
        turret.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
        turret.setMode(DcMotor.RunMode.RUN_WITHOUT_ENCODER);

        boolean shooterOn = false;
        boolean upPrev = false, downPrev = false;
        waitForStart();
        while (opModeIsActive()) {
            double x = gamepad1.right_stick_x;
            turret.setPower(Math.abs(x) < DEADZONE ? 0 : x);
            if (gamepad1.y) {
                turret.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
                turret.setMode(DcMotor.RunMode.RUN_WITHOUT_ENCODER);
            }

            if (gamepad1.right_bumper) shooterOn = true;
            if (gamepad1.left_bumper) shooterOn = false;
            if (gamepad1.dpad_up && !upPrev) flywheelRpm += 100;
            if (gamepad1.dpad_down && !downPrev) flywheelRpm = Math.max(0, flywheelRpm - 100);
            upPrev = gamepad1.dpad_up;
            downPrev = gamepad1.dpad_down;

            double tRpm = turretRpm();
            double motorRpm = shooterOn ? shooterMotorRpm(flywheelRpm, tRpm) : 0;
            motorRpm = Math.max(-1150, Math.min(1150, motorRpm));
            shooter.setVelocity(motorRpm / 60.0 * TICKS_PER_REV_1150);

            lift.setPower(gamepad1.a ? FEED_POWER : 0);
            intake.setPower(gamepad1.b ? INTAKE_POWER : 0);

            double cRpmNow = shooter.getVelocity() / TICKS_PER_REV_1150 * 60.0 * Z_A / Z_C - TURRET_SIGN * tRpm * Z_S / Z_C;
            telemetry.addData("turret deg / rpm", "%.1f / %.1f", turretDeg(), tRpm);
            telemetry.addData("flywheel target / now rpm", "%.0f / %.0f", flywheelRpm, cRpmNow * SHOOTER_OUT_RATIO);
            telemetry.addData("shooter motor cmd rpm", "%.0f (limit 1150)", motorRpm);
            telemetry.update();
        }
    }
}
