package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.Servo;

/**
 * REV Smart Robot Servo (REV-41-3334) controlled by the joystick, +/-90 deg around the centre.
 *
 *   Left stick X pushed LEFT  -> servo turns to -90 deg
 *   Left stick X pushed RIGHT -> servo turns to +90 deg
 *   (position follows the stick; stick in the middle = servo at centre)
 *
 * The turret test uses the RIGHT stick, so this one uses the LEFT stick: no conflict.
 * Use this to test one servo at a time (hood, kicker/gate, Garden): change SERVO_NAME.
 */
@TeleOp(name = "Servo Joystick +-90", group = "Test")
public class ServoTest extends LinearOpMode {

    // ---- Configure these ----
    static final String SERVO_NAME = "servo";      // name in the Robot Configuration
    static final boolean REVERSE = false;          // true if left/right is swapped

    // REV Smart Robot Servo in 270-degree servo mode: setPosition 0..1 = 0..270 deg.
    static final double SERVO_RANGE_DEG = 270.0;
    static final double MAX_DEG = 90.0;            // how far from the centre in each direction
    static final double CENTER_POS = 0.5;          // centre of the servo travel
    static final double DEADZONE = 0.05;
    // -------------------------

    @Override
    public void runOpMode() {
        Servo servo = hardwareMap.get(Servo.class, SERVO_NAME);

        servo.setPosition(CENTER_POS);
        telemetry.addLine("Servo at centre. Left stick X: left = -90, right = +90.");
        telemetry.update();

        waitForStart();

        while (opModeIsActive()) {
            double stick = gamepad1.left_stick_x;               // -1 ... +1
            if (Math.abs(stick) < DEADZONE) {
                stick = 0;
            }
            if (REVERSE) {
                stick = -stick;
            }

            double angleDeg = stick * MAX_DEG;                  // -90 ... +90
            double position = CENTER_POS + angleDeg / SERVO_RANGE_DEG;
            position = Math.max(0.0, Math.min(1.0, position));
            servo.setPosition(position);

            telemetry.addData("Stick X", "%.2f", gamepad1.left_stick_x);
            telemetry.addData("Angle (deg)", "%.0f", angleDeg);
            telemetry.addData("Servo position", "%.3f", position);
            telemetry.update();
        }
    }
}
