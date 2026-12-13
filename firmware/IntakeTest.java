package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorEx;
import com.qualcomm.robotcore.hardware.DcMotorSimple;
import org.firstinspires.ftc.robotcore.external.navigation.CurrentUnit;

/**
 * Intake: ONE REV HD Hex (REV-41-1291) + gearbox, drives 6 roller chain loops.
 *
 *   Right trigger -> intake IN  (analog power)
 *   Left trigger  -> intake OUT (reverse, unjam)
 *   A             -> full power IN (latched on/off)
 *   Left bumper   -> stop
 *
 * Runs on plain power (no PID): power 1.0 is already the maximum possible speed.
 * If it is still slow, the reason is the gearbox, not the code:
 *   free speed at output = 6000 RPM / GEARBOX_RATIO   (20:1 -> 300 RPM, 12:1 -> 500 RPM, 5:1 -> 1200 RPM)
 * Set GEARBOX_RATIO below to what is really installed so telemetry shows true RPM.
 */
@TeleOp(name = "Intake HD Hex", group = "Test")
public class IntakeTest extends LinearOpMode {

    // ---- Configure these ----
    static final String MOTOR_NAME = "intake";            // name in the Robot Configuration
    static final DcMotorSimple.Direction DIR = DcMotorSimple.Direction.FORWARD;  // flip if it spins the wrong way

    static final double TICKS_PER_MOTOR_REV = 28.0;       // HD Hex encoder, before the gearbox
    static final double GEARBOX_RATIO = 2.89;             // single REV "3:1" cartridge (real ratio ~2.89); set to what is installed
    static final boolean USE_VELOCITY = false;            // false = plain power 1.0 = MAX RPM (~2000-2300 on 3:1); true = hold TARGET_OUT_RPM with the motor PID
    static final double TARGET_OUT_RPM = 1300.0;          // roller-side speed at full trigger (drill at 1350 RPM worked well)
    static final double MAX_POWER = 1.0;                  // do not lower it if you want speed
    // -------------------------

    @Override
    public void runOpMode() {
        DcMotorEx intake = hardwareMap.get(DcMotorEx.class, MOTOR_NAME);
        intake.setDirection(DIR);
        intake.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);   // stops balls rolling back
        intake.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
        intake.setMode(USE_VELOCITY ? DcMotor.RunMode.RUN_USING_ENCODER   // velocity PID
                                    : DcMotor.RunMode.RUN_WITHOUT_ENCODER); // plain power

        telemetry.addLine("RT = in, LT = out, A = latch full power, LB = stop");
        telemetry.update();

        waitForStart();

        boolean latched = false, aPrev = false;
        while (opModeIsActive()) {
            if (gamepad1.a && !aPrev) latched = !latched;
            aPrev = gamepad1.a;
            if (gamepad1.left_bumper) latched = false;

            double power;
            if (gamepad1.left_bumper)            power = 0;
            else if (gamepad1.left_trigger > 0.05) power = -gamepad1.left_trigger;
            else if (latched)                    power = 1.0;
            else                                 power = gamepad1.right_trigger;

            if (USE_VELOCITY && power != 0) {
                // output RPM -> motor-shaft ticks per second
                double targetTps = power * TARGET_OUT_RPM * GEARBOX_RATIO / 60.0 * TICKS_PER_MOTOR_REV;
                intake.setVelocity(targetTps);
            } else {
                intake.setPower(power * MAX_POWER);
            }

            double outRpm = intake.getVelocity() / TICKS_PER_MOTOR_REV * 60.0 / GEARBOX_RATIO;
            double amps = intake.getCurrent(CurrentUnit.AMPS);
            telemetry.addData("Power", "%.2f", power);
            telemetry.addData("Output RPM (measured)", "%.0f", outRpm);
            telemetry.addData("Target output RPM", "%.0f", Math.abs(power) * (USE_VELOCITY ? TARGET_OUT_RPM : 0));
            telemetry.addData("Free speed at output", "%.0f RPM", 6000.0 / GEARBOX_RATIO);
            telemetry.addData("Current A", "%.1f", amps);
            telemetry.update();
        }
        intake.setPower(0);
    }
}
