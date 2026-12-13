package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorSimple;

/**
 * Turret yaw control: REV Core Hex (REV-41-1300) driving the turret ring gear.
 *
 *   Right stick X pushed RIGHT -> turret turns right
 *   Right stick X pushed LEFT  -> turret turns left
 *   (power is proportional to the stick, full deflection = 100%)
 *   Y -> re-zero encoder (do this with the turret centered!)
 *
 * Soft limits stop the motor at +/-135 deg so the printed hard stops are never hit.
 * If the turret turns the wrong way, flip MOTOR_DIRECTION.
 */
@TeleOp(name = "Turret Joystick 100%", group = "Test")
public class TurretTest extends LinearOpMode {

    // ---- Configure these ----
    static final String MOTOR_NAME = "turret";            // name in the Robot Configuration
    static final DcMotorSimple.Direction MOTOR_DIRECTION = DcMotorSimple.Direction.FORWARD;
    static final double MAX_POWER = 1.0;                  // 100 %
    static final double DEADZONE = 0.05;                  // ignore stick drift

    // Core Hex: 288 ticks per output-shaft revolution (4 x 72:1).
    // GEAR_RATIO = turret ring teeth / drive gear teeth (~3.0-4.0). Set the real value from CAD.
    static final double TICKS_PER_MOTOR_REV = 288.0;
    static final double GEAR_RATIO = 3.5;
    static final double LIMIT_DEG = 135.0;
    static final boolean USE_SOFT_LIMITS = true;
    // -------------------------

    private DcMotor turret;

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
        if (USE_SOFT_LIMITS && ((power > 0 && a >= LIMIT_DEG) || (power < 0 && a <= -LIMIT_DEG))) {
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

        telemetry.addLine("Center the turret, then press START.");
        telemetry.addLine("Right stick X: left = turn left, right = turn right.");
        telemetry.update();

        waitForStart();

        while (opModeIsActive()) {
            if (gamepad1.y) {
                zeroEncoder();
            }

            double stick = gamepad1.right_stick_x;          // -1 (left) ... +1 (right)
            if (Math.abs(stick) < DEADZONE) {
                stick = 0;
            }
            drive(stick * MAX_POWER);

            telemetry.addData("Stick X", "%.2f", gamepad1.right_stick_x);
            telemetry.addData("Power", "%.2f", turret.getPower());
            telemetry.addData("Ticks", turret.getCurrentPosition());
            telemetry.addData("Angle (deg)", "%.1f", angleDeg());
            if (USE_SOFT_LIMITS && Math.abs(angleDeg()) >= LIMIT_DEG) {
                telemetry.addLine("!! SOFT LIMIT REACHED !!");
            }
            telemetry.update();
        }
        turret.setPower(0);
    }
}
