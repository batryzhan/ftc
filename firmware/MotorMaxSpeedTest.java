package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorEx;
import com.qualcomm.robotcore.hardware.DcMotorSimple;
import org.firstinspires.ftc.robotcore.external.navigation.CurrentUnit;

/**
 * Max-speed check for ONE REV HD Hex motor (REV-41-1291) with any gearbox.
 *
 *   A            -> start / stop the test (ramps power 0 -> 1.0, holds 1.0)
 *   B            -> reset the recorded maximum
 *   Left stick Y -> manual power instead (while A test is off)
 *
 * Reads the motor encoder (28 ticks per motor-shaft rev), and compares the measured
 * speed with the theoretical free speed:  6000 RPM / GEARBOX_RATIO.
 *
 * How to read the result (after ~3 s at power 1.0):
 *   measured >= ~90% of free speed -> motor and wiring are fine; to go faster use a lower ratio
 *   measured  < ~80% of free speed -> friction, tight chain, low battery or wrong GEARBOX_RATIO
 *   measured ~ 0 but current high  -> jam / stall
 */
@TeleOp(name = "Motor Max Speed Test", group = "Test")
public class MotorMaxSpeedTest extends LinearOpMode {

    // ---- Configure these ----
    static final String MOTOR_NAME = "intake";   // name in the Robot Configuration
    static final DcMotorSimple.Direction DIR = DcMotorSimple.Direction.FORWARD;
    static final double GEARBOX_RATIO = 10.0;    // total ratio on the motor (10:1 now)
    static final double RAMP_SECONDS = 1.5;      // time to go from 0 to full power
    // -------------------------

    static final double TICKS_PER_MOTOR_REV = 28.0;
    static final double MOTOR_FREE_RPM = 6000.0;

    @Override
    public void runOpMode() {
        DcMotorEx motor = hardwareMap.get(DcMotorEx.class, MOTOR_NAME);
        motor.setDirection(DIR);
        motor.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.FLOAT);
        motor.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
        motor.setMode(DcMotor.RunMode.RUN_WITHOUT_ENCODER);   // plain power = real max speed

        double freeOut = MOTOR_FREE_RPM / GEARBOX_RATIO;

        telemetry.addLine("A = start/stop test, B = reset max");
        telemetry.addData("Theoretical free speed (output)", "%.0f RPM", freeOut);
        telemetry.update();

        waitForStart();

        boolean testing = false, aPrev = false;
        double maxOut = 0, maxAmps = 0;
        long startMs = 0;

        while (opModeIsActive()) {
            if (gamepad1.a && !aPrev) {
                testing = !testing;
                startMs = System.currentTimeMillis();
            }
            aPrev = gamepad1.a;
            if (gamepad1.b) { maxOut = 0; maxAmps = 0; }

            double power;
            if (testing) {
                double t = (System.currentTimeMillis() - startMs) / 1000.0;
                power = Math.min(1.0, t / RAMP_SECONDS);
            } else {
                power = -gamepad1.left_stick_y;
            }
            motor.setPower(power);

            double motorRpm = motor.getVelocity() / TICKS_PER_MOTOR_REV * 60.0;
            double outRpm = motorRpm / GEARBOX_RATIO;
            double amps = motor.getCurrent(CurrentUnit.AMPS);
            maxOut = Math.max(maxOut, Math.abs(outRpm));
            maxAmps = Math.max(maxAmps, amps);

            telemetry.addData("Mode", testing ? "TEST (ramp to 1.0)" : "manual / idle");
            telemetry.addData("Power", "%.2f", power);
            telemetry.addData("Motor shaft RPM", "%.0f / %.0f", Math.abs(motorRpm), MOTOR_FREE_RPM);
            telemetry.addData("Output RPM now", "%.0f", Math.abs(outRpm));
            telemetry.addData("Output RPM MAX", "%.0f of %.0f free (%.0f%%)",
                    maxOut, freeOut, 100.0 * maxOut / freeOut);
            telemetry.addData("Current A (now / max)", "%.1f / %.1f", amps, maxAmps);
            telemetry.addData("Battery V", "%.1f", hardwareMap.voltageSensor.iterator().next().getVoltage());

            if (testing && power >= 1.0) {
                double pct = 100.0 * Math.abs(outRpm) / freeOut;
                if (amps > 8.0 && pct < 20) telemetry.addLine("!! STALL / JAM: stop and check the mechanism !!");
                else if (pct >= 90) telemetry.addLine("OK: near free speed. For faster, lower the gear ratio.");
                else if (pct < 80) telemetry.addLine("LOW: friction, tight chain, weak battery, or wrong GEARBOX_RATIO");
            }
            telemetry.update();
        }
        motor.setPower(0);
    }
}
