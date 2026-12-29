/* spyro.smooth-motion: a new picture every VBlank while a level is played (50 a second in place of 25).
 *
 * The game counts the VBlanks a picture took (main, 0x80015E00) and moves by that many, but never by less than 2, and it shows a new
 * picture only when 2 VBlanks passed since the one before (each of its flip loops). With the option on, and only while a level is
 * played (state 0), both limits are 1. A picture that takes longer still counts its 2 VBlanks: the game is slower to draw, not slower.
 * The console has not the time to work and draw in 1 VBlank: the guest processor is charged a third while a level is played
 * (game.toml, [timing]), except in the flip loops, whose VSync(0) counts its own turns before it gives up.
 * Menus, pause, dragons, fairy and film scenes keep the game's own 2.
 * The level's objects (creatures, moving things) are updated every other 1-VBlank turn, given the 2 VBlanks that passed, as at 25
 * pictures: the game's own movement routines (0x8003d1dc..) know 2, 3 and 4 VBlanks and take 1 for 2, so given 1 they go twice as fast.
 * Spyro and the camera are updated, and everything is drawn, 50 times a second. What lasts one turn and concerns them is carried
 * over the turn they skip: a button newly pressed (0x8007DD08, read by level code for prompts and skips) is given to their next
 * update, and the bits they raise in 0x8007F414, which Spyro's update clears every turn, are raised again.
 * Outside the objects' update, animations advance by one step of 2 VBlanks each update (0x8005792c, with a second pass only when the
 * count is 3 or 4): on a 1-VBlank update the step is halved, the odd unit on every other one.
 * What advances by a fixed amount per update or picture, whatever its length, advances on every other 1-VBlank one, or by half as
 * much: the update counter 0x8007BFF8 (blinks, short waits), the two phases of 0x8005623c (+2 each picture) and the gem counts
 * on screen (0x80059ff4: rolling figures, sliding, time shown, pulse).
 * While gliding (0x8004a76c's states) the game does not add gravity up: it sets the fall speed to the measured one plus gravity, once
 * per update. A 1-VBlank update adds half of what a 2-VBlank one does. The glide's first update starts from the speed measured over
 * the last 2 VBlanks, as it does at 25 pictures: the last VBlank alone is already faster, and that difference would stay all the fall.
 * Only for a fall, and only when the two speeds are close: pressed while rising, the game has just set the speed to 0 (0x80044ABC),
 * and after a save state is loaded the speed kept from before is another one.
 * Which one is "every other" comes from a count of the main loop's turns: the game's VBlank count restarts at each turn.
 * Not covered: what a level's own code does once per update outside its objects, such as its particles (some sparkles and other
 * effects may appear twice as often).
 *
 * The hooks run before one instruction each (game.toml, mod_instruction_sites); no instruction is changed. */
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>

#include "cpu_state.h"
#include "mod_plugins.h"

namespace {

constexpr const char* kId = "spyro.smooth-motion";
constexpr uint32_t kState = 0x8007C0A4u;  /* 0 = a level is played */
constexpr uint32_t kSlti2 = 0x28420002u;  /* slti $v0,$v0,2 */
constexpr uint32_t kDeltaFloor = 0x80015E0Cu;
constexpr uint32_t kDelta = 0x8007BF94u;   /* VBlanks this update moves by */
constexpr uint32_t kAnimStep = 0x80057970u, kSrlv = 0x01C52806u; /* srlv $a1,$a1,$t6 */
constexpr uint32_t kCountStore = 0x80038CB4u, kLuiAt = 0x3C018008u; /* $v0 = update counter + 1, not yet stored */
constexpr uint32_t kPhaseStore = 0x8005628Cu, kSwPhase = 0xAC22C128u; /* $v0, $v1 = the two phases + 2, not yet stored */
constexpr uint32_t kFlipWaits[] = {
    0x8001E22Cu, 0x8001E260u, 0x80020F14u, 0x80020F48u, 0x800212E4u, 0x80021318u, 0x80021FC4u, 0x80021FF8u, 0x80023010u, 0x80023044u,
    0x80023548u, 0x8002357Cu, 0x80023B0Cu, 0x80023B40u, 0x80023D00u, 0x80023D34u, 0x800240FCu, 0x80024130u};

/* The gem counts on screen: one step per update. Before each of these, on a held update, the step is taken back. */
struct Step { uint32_t at, word; int reg, back; };
constexpr Step kHud[] = {
    {0x8005A140u, 0xA022E93Du, 2, -1},  /* sliding in, +1 */
    {0x8005A1A4u, 0x24420001u, 2, -1},  /* time shown, +1 */
    {0x8005A210u, 0xA022E93Du, 2, 32},  /* turning figure, -32 */
    {0x8005A230u, 0xA0620000u, 2, 16},  /* turning figure, -16 */
    {0x8005A370u, 0xA022E93Du, 2, 1},   /* sliding out, -1 */
    {0x8005A458u, 0xA022E93Eu, 2, -1},  /* the other count: sliding in, */
    {0x8005A488u, 0x24420001u, 2, -1},  /* time shown, */
    {0x8005A4ECu, 0xA022E93Eu, 2, 1}};  /* sliding out */
constexpr uint32_t kGlideFalls[] = {0x8004BD4Cu, 0x8004BFB0u}; /* $v0 = measured fall speed, $v1 = gravity, not yet added */
constexpr uint32_t kAdduFall = 0x00431021u;                     /* addu $v0,$v0,$v1 */
/* The level's objects are updated by its own function, called at 0x80038CF0: jalr $v0. It copies the frame time to 0x8007BF8C, which
 * their movement routines read. */
constexpr uint32_t kObjects = 0x80038CF0u, kJalr = 0x0040F809u, kObjectsDone = 0x80038CF8u, kLuiV1 = 0x3C038008u;
constexpr uint32_t kNothing = 0x8003195Cu;        /* a function of the game that only returns */
constexpr uint32_t kPressed = 0x8007DD08u;        /* buttons newly pressed, for one turn of the main loop */
constexpr uint32_t kSignals = 0x8007F414u;        /* bits Spyro's update reads and clears every turn */
constexpr uint32_t kRise = 0x8007F4FCu;                         /* Spyro's vertical speed, measured on the last movement */
constexpr int32_t kRiseStep = 384;                              /* more than one VBlank of a jump changes it by */
constexpr uint32_t kRollStore = 0x8005A2B8u, kSwRoll = 0xAE020000u;   /* $v0 = the figure shown + 1 or 8, $a0 = the figure shown */
constexpr uint32_t kPulseStore = 0x8005A3DCu, kSbPulse = 0xA0620000u; /* $v0 = the pulse's phase + 8 */

/* The debug command "spyro_smooth 0|1" compares both in one run of a test. */
std::atomic<int> paused_by_test{0};
uint32_t loops; /* main loop turns, counted by delta_floor (game thread only) */
int32_t rise_last, rise_before; /* kRise at the start of this turn and of the one before */
uint32_t glide_loop;            /* the last turn that added gravity to a glide */
bool glide_big;                 /* the next odd step of a glide is the larger one */

uint32_t owed;                  /* VBlanks passed that the objects have not been given */
uint32_t given_over;            /* the frame time to put back after their update, 0 when it was not changed */
bool objects_running;           /* between the two hooks of an update that was not skipped */
uint32_t pressed_kept;          /* presses of the skipped turns, not yet given to the objects */
uint32_t pressed_added;         /* those added to the game's word for the update that runs */
uint32_t signals_before;        /* kSignals before their update */
uint32_t signals_raised;        /* the bits their last update raised */

bool short_update() { return psx_mod_read_word(kDelta) == 1u; }
bool held() { return short_update() && !(loops & 1u); }

bool fast() { return !paused_by_test.load(std::memory_order_relaxed) && psx_mod_read_word(kState) == 0; }

/* The value taken when the count is under 2 is $s1, which main sets once before its loop. */
void delta_floor(CPUState* cpu, uint32_t) {
    const bool f = fast();
    ++loops;
    rise_before = rise_last;
    rise_last = static_cast<int32_t>(psx_mod_read_word(kRise));
    cpu->gpr[17] = f ? 1u : 2u;
    if (!f) owed = pressed_kept = signals_raised = 0;
    psx_mod_set_guest_cycle_scale_gate(f ? 1 : 0);
}

void objects_begin(CPUState* cpu, uint32_t) {
    const uint32_t delta = psx_mod_read_word(kDelta);
    given_over = 0;
    objects_running = false;
    owed += delta;
    if (owed < 2u) {
        pressed_kept |= psx_mod_read_word(kPressed);
        psx_mod_write_word(kSignals, psx_mod_read_word(kSignals) | signals_raised);
        cpu->gpr[2] = kNothing;
        return;
    }
    const uint32_t give = owed > 4u ? 4u : owed;
    owed = 0;
    if (give != delta) {
        given_over = delta;
        psx_mod_write_word(kDelta, give);
    }
    const uint32_t pressed = psx_mod_read_word(kPressed);
    pressed_added = pressed_kept & ~pressed;
    pressed_kept = 0;
    if (pressed_added) psx_mod_write_word(kPressed, pressed | pressed_added);
    signals_before = psx_mod_read_word(kSignals);
    objects_running = true;
}

/* Also reached after a skipped update: the function that only returns comes back here. */
void objects_end(CPUState*, uint32_t) {
    if (!objects_running) return;
    objects_running = false;
    if (pressed_added) psx_mod_write_word(kPressed, psx_mod_read_word(kPressed) & ~pressed_added);
    signals_raised = psx_mod_read_word(kSignals) & ~signals_before;
    if (given_over) psx_mod_write_word(kDelta, given_over);
    given_over = 0;
}

/* $v0 = VBlanks since the last picture was shown; under 2 the loop waits one more. */
void flip_wait(CPUState* cpu, uint32_t) {
    const bool f = fast();
    const bool go = f && static_cast<int32_t>(cpu->gpr[2]) >= 1;
    if (go) {
        if (cpu->gpr[2] == 1u) psx_mod_counter_add("spyro.smooth.pictures_after_1_vblank", 1);
        cpu->gpr[2] = 2u;
    }
    psx_mod_set_guest_cycle_scale_gate(go ? 1 : 0); /* open for the next step and picture, shut while the loop waits */
}

/* $a1 = the object's animation step, $t6 = the shift the caller asks for (0 in the pass every update makes). */
void anim_step(CPUState* cpu, uint32_t) {
    if (cpu->gpr[14] == 0u && short_update()) cpu->gpr[5] = (cpu->gpr[5] + (loops & 1u)) >> 1;
}

void update_count(CPUState* cpu, uint32_t) {
    if (held()) cpu->gpr[2] -= 1u;
}

void phases(CPUState* cpu, uint32_t) {
    if (!short_update()) return;
    cpu->gpr[2] = (cpu->gpr[2] - 1u) & 0xFFFu;
    cpu->gpr[3] = (cpu->gpr[3] - 1u) & 0xFFFu;
}

/* A 2-VBlank update keeps the speed in steps of 32, so gravity takes g rounded down to 32 from it; a 1-VBlank update keeps it in
 * steps of 64. Half of that rounded figure, given as two whole steps of 64 in turn when it is not one, falls as fast as the game. */
void glide_fall(CPUState* cpu, uint32_t) {
    const bool first = loops - glide_loop > 1u;
    glide_loop = loops;
    if (!short_update()) return;
    if (first) {
        const int32_t now = static_cast<int32_t>(cpu->gpr[2]);
        if (now < 0 && rise_before - now <= kRiseStep && now - rise_before <= kRiseStep)
            cpu->gpr[2] = static_cast<uint32_t>((now + rise_before) / 2);
        glide_big = false;
    }
    int32_t half = (static_cast<int32_t>(cpu->gpr[3]) & ~31) / 2;
    if (half & 63) {
        half += glide_big ? -32 : 32;
        glide_big = !glide_big;
    }
    cpu->gpr[3] = static_cast<uint32_t>(half);
}

void hud_step(CPUState* cpu, uint32_t address) {
    if (!held()) return;
    for (const Step& h : kHud)
        if ((h.at & 0x1FFFFFFFu) == (address & 0x1FFFFFFFu)) cpu->gpr[h.reg] += static_cast<uint32_t>(h.back);
}

void hud_roll(CPUState* cpu, uint32_t) {
    if (held()) cpu->gpr[2] = cpu->gpr[4];
}

void hud_pulse(CPUState* cpu, uint32_t) {
    if (short_update()) cpu->gpr[2] -= 4u;
}

int command(const char* args, char* reply, int cap) {
    paused_by_test = args && std::strcmp(args, "0") == 0;
    std::snprintf(reply, static_cast<size_t>(cap), "spyro_smooth %s", paused_by_test ? "off" : "on");
    return 0;
}

bool register_all() {
    bool ok = psx_mod_register_instruction_plugin(kId, kDeltaFloor, kSlti2, delta_floor);
    ok = psx_mod_register_instruction_plugin(kId, kObjects, kJalr, objects_begin) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kObjectsDone, kLuiV1, objects_end) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kAnimStep, kSrlv, anim_step) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kCountStore, kLuiAt, update_count) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kPhaseStore, kSwPhase, phases) && ok;
    for (const Step& h : kHud) ok = psx_mod_register_instruction_plugin(kId, h.at, h.word, hud_step) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kRollStore, kSwRoll, hud_roll) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kPulseStore, kSbPulse, hud_pulse) && ok;
    for (uint32_t at : kGlideFalls) ok = psx_mod_register_instruction_plugin(kId, at, kAdduFall, glide_fall) && ok;
    for (uint32_t at : kFlipWaits) ok = psx_mod_register_instruction_plugin(kId, at, kSlti2, flip_wait) && ok;
    return psx_mod_register_command("spyro_smooth", command) && ok;
}

const bool registered = register_all();

}  // namespace
