package org.firstinspires.ftc.teamcode;

import com.qualcomm.robotcore.eventloop.opmode.LinearOpMode;
import com.qualcomm.robotcore.eventloop.opmode.TeleOp;
import com.qualcomm.robotcore.hardware.DcMotor;
import com.qualcomm.robotcore.hardware.DcMotorEx;
import com.qualcomm.robotcore.hardware.DcMotorSimple;
import com.qualcomm.robotcore.util.ElapsedTime;

/**
 * Intake: one REV HD Hex (REV-41-1291) + 3:1 UltraPlanetary cartridge (real ratio ~2.89).
 * Velocity mode: the motor PID holds the selected RPM at the rollers, even with pollen loading it.
 *
 *   Right trigger -> intake IN  at the selected RPM (analog scaling)
 *   Left trigger  -> intake OUT at the selected RPM (reverse, clears jams)
 *   A             -> latch IN on/off
 *   D-pad UP      -> next RPM mode (faster)
 *   D-pad DOWN    -> previous RPM mode (slower)
 *   Left bumper   -> stop / unlatch
 *
 * Default mode = 1000 RPM. Add or change modes in RPM_MODES.
 * Max possible on 3:1 is about 2000 RPM (6000 / 2.89), so keep modes below ~1900.
 */
@TeleOp(name = "Intake", group = "Main")
public class IntakeTeleOp extends LinearOpMode {

    // ---- Configure these ----
    static final String MOTOR_NAME = "intake";                                     // name in Robot Configuration
    static final DcMotorSimple.Direction DIR = DcMotorSimple.Direction.REVERSE;    // REVERSE: right trigger = intake. Set FORWARD to swap back

    static final double TICKS_PER_MOTOR_REV = 28.0;   // HD Hex encoder, before the gearbox
    static final double GEARBOX_RATIO = 2.89;         // real ratio of the "3:1" cartridge

    // RPM at the rollers; D-pad up/down switches between them. Add more here.
    static final double[] RPM_MODES = {600, 800, 1000, 1200, 1400, 1600, 1800};
    static final int DEFAULT_MODE = 0;                // index in RPM_MODES -> 600 RPM

    // Auto-unjam: if the rollers are commanded IN but turn slower than JAM_FRACTION of the
    // target for JAM_TIME_S (pollen wedged), reverse briefly, then try again.
    static final boolean AUTO_UNJAM = true;
    static final double JAM_FRACTION = 0.25;
    static final double JAM_TIME_S = 0.35;
    static final double UNJAM_REVERSE_S = 0.20;
    static final double UNJAM_POWER = 0.8;
    // -------------------------

    @Override
    public void runOpMode() {
        DcMotorEx intake = hardwareMap.get(DcMotorEx.class, MOTOR_NAME);
        intake.setDirection(DIR);
        intake.setZeroPowerBehavior(DcMotor.ZeroPowerBehavior.BRAKE);
        intake.setMode(DcMotor.RunMode.STOP_AND_RESET_ENCODER);
        intake.setMode(DcMotor.RunMode.RUN_USING_ENCODER);   // velocity PID

        ElapsedTime jamTimer = new ElapsedTime();
        ElapsedTime unjamTimer = new ElapsedTime();
        boolean jammed = false, unjamming = false;
        int mode = DEFAULT_MODE;
        boolean latched = false, aPrev = false, upPrev = false, downPrev = false;

        telemetry.addLine("RT in, LT out, A latch, DPAD UP/DOWN = RPM mode, LB stop");
        telemetry.update();
        waitForStart();

        while (opModeIsActive()) {
            if (gamepad1.dpad_up && !upPrev && mode < RPM_MODES.length - 1) mode++;
            if (gamepad1.dpad_down && !downPrev && mode > 0) mode--;
            upPrev = gamepad1.dpad_up;
            downPrev = gamepad1.dpad_down;

            if (gamepad1.a && !aPrev) latched = !latched;
            aPrev = gamepad1.a;
            if (gamepad1.left_bumper) latched = false;

            double cmd;   // -1..1 share of the selected RPM
            if (gamepad1.left_bumper)                 cmd = 0;
            else if (gamepad1.left_trigger > 0.05)    cmd = -gamepad1.left_trigger;
            else if (latched)                         cmd = 1.0;
            else                                      cmd = gamepad1.right_trigger;

            double targetRpm = cmd * RPM_MODES[mode];
            double outRpm = intake.getVelocity() / TICKS_PER_MOTOR_REV * 60.0 / GEARBOX_RATIO;

            // jam detection (only when going IN)
            if (AUTO_UNJAM && !unjamming && cmd > 0.3 && outRpm < JAM_FRACTION * targetRpm) {
                if (!jammed) { jamTimer.reset(); jammed = true; }
                if (jamTimer.seconds() > JAM_TIME_S) {
                    unjamming = true;
                    unjamTimer.reset();
                    jammed = false;
                }
            } else if (!unjamming) {
                jammed = false;
            }

            if (unjamming) {
                intake.setMode(DcMotor.RunMode.RUN_WITHOUT_ENCODER);
                intake.setPower(-UNJAM_POWER);
                if (unjamTimer.seconds() > UNJAM_REVERSE_S) {
                    unjamming = false;
                    intake.setMode(DcMotor.RunMode.RUN_USING_ENCODER);
                }
            } else {
                // output RPM -> motor-shaft ticks per second
                intake.setVelocity(targetRpm * GEARBOX_RATIO / 60.0 * TICKS_PER_MOTOR_REV);
            }

            telemetry.addData("Mode", "%d / %d  (%.0f RPM)", mode + 1, RPM_MODES.length, RPM_MODES[mode]);
            telemetry.addData("Target RPM", "%.0f", targetRpm);
            telemetry.addData("Measured RPM", "%.0f", outRpm);
            telemetry.addData("Latched", latched);
            telemetry.addData("Unjamming", unjamming);
            telemetry.update();
        }
        intake.setPower(0);
    }
}
