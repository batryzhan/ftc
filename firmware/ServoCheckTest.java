package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.Servo;

/**
 * Servo check for the REV Smart Robot Servo (REV-41-3334): find the working positions
 * (hood, gate, Garden) and make sure the servo moves smoothly and holds.
 *
 *   A            -> go to 0.00  (one end)
 *   B            -> go to 0.50  (centre)
 *   Y            -> go to 1.00  (other end)
 *   X            -> slow sweep 0 <-> 1 on/off
 *   D-pad UP     -> position +0.01 (fine adjust)
 *   D-pad DOWN   -> position -0.01
 *   D-pad RIGHT  -> position +0.05
 *   D-pad LEFT   -> position -0.05
 *   Right bumper -> hold the current position and print it (write it down!)
 *
 * Change SERVO_NAME to test another servo. The servo is in 270 deg mode:
 * position 0..1 = 0..270 deg. Move gently the first time: if the mechanism hits something,
 * let go of the buttons and note the position just before it (that is your limit).
 */
@TeleOp(name = "Servo Check (presets + sweep)", group = "Test")
public class ServoCheckTest extends LinearOpMode {

    // ---- Configure these ----
    static final String SERVO_NAME = "servo";      // name in the Robot Configuration
    static final boolean REVERSE = false;          // true if the direction is swapped
    static final double SERVO_RANGE_DEG = 270.0;
    static final double START_POS = 0.5;
    static final double LIMIT_MIN = 0.0;           // narrow these once you know the safe travel
    static final double LIMIT_MAX = 1.0;
    static final double SWEEP_SPEED = 0.25;        // position units per second (0.25 = 4 s end to end)
    // -------------------------

    private static double clamp(double v) {
        return Math.max(LIMIT_MIN, Math.min(LIMIT_MAX, v));
    }

    @Override
    public void runOpMode() {
        Servo servo = hardwareMap.get(Servo.class, SERVO_NAME);
        if (REVERSE) {
            servo.setDirection(Servo.Direction.REVERSE);
        }

        double pos = clamp(START_POS);
        servo.setPosition(pos);

        telemetry.addLine("A=0  B=0.5  Y=1  X=sweep  D-pad=fine/coarse adjust");
        telemetry.addData("Servo", SERVO_NAME);
        telemetry.update();

        waitForStart();

        boolean sweep = false, xPrev = false;
        double sweepDir = 1.0;
        boolean upPrev = false, downPrev = false, rightPrev = false, leftPrev = false;
        long last = System.nanoTime();

        while (opModeIsActive()) {
            long now = System.nanoTime();
            double dt = (now - last) / 1e9;
            last = now;

            if (gamepad1.a) { pos = 0.0;  sweep = false; }
            if (gamepad1.b) { pos = 0.5;  sweep = false; }
            if (gamepad1.y) { pos = 1.0;  sweep = false; }

            if (gamepad1.x && !xPrev) sweep = !sweep;
            xPrev = gamepad1.x;

            if (gamepad1.dpad_up && !upPrev)       { pos += 0.01; sweep = false; }
            if (gamepad1.dpad_down && !downPrev)   { pos -= 0.01; sweep = false; }
            if (gamepad1.dpad_right && !rightPrev) { pos += 0.05; sweep = false; }
            if (gamepad1.dpad_left && !leftPrev)   { pos -= 0.05; sweep = false; }
            upPrev = gamepad1.dpad_up;
            downPrev = gamepad1.dpad_down;
            rightPrev = gamepad1.dpad_right;
            leftPrev = gamepad1.dpad_left;

            if (sweep && !gamepad1.right_bumper) {
                pos += sweepDir * SWEEP_SPEED * dt;
                if (pos >= LIMIT_MAX) { pos = LIMIT_MAX; sweepDir = -1.0; }
                if (pos <= LIMIT_MIN) { pos = LIMIT_MIN; sweepDir = 1.0; }
            }

            pos = clamp(pos);
            servo.setPosition(pos);

            telemetry.addData("Position", "%.3f", pos);
            telemetry.addData("Angle (deg)", "%.0f", pos * SERVO_RANGE_DEG);
            telemetry.addData("Sweep", sweep ? "ON" : "off");
            if (gamepad1.right_bumper) {
                telemetry.addLine("HOLD -> write down: " + String.format("%.3f", pos));
            }
            telemetry.update();
        }
    }
}
