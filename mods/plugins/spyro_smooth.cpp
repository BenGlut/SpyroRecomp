/* spyro.smooth-motion: a new picture every VBlank while a level is played (50 a second in place of 25).
 *
 * The game counts the VBlanks a picture took (main, 0x80015E00) and moves by that many, but never by less than 2, and it shows a new
 * picture only when 2 VBlanks passed since the one before (each of its flip loops). With the option on, and only while a level is
 * played (state 0), both limits are 1. A picture that takes longer still counts its 2 VBlanks: the game is slower to draw, not slower.
 * The console has not the time to work and draw in 1 VBlank: the guest processor is charged a third while a level is played
 * (game.toml, [timing]), except in the flip loops, whose VSync(0) counts its own turns before it gives up.
 * Menus, pause, dragons, fairy and film scenes keep the game's own 2.
 * Objects' animations advance by one step of 2 VBlanks each update (0x8005792c, with a second pass only when the count is 3 or 4):
 * on a 1-VBlank update the step is halved, the odd unit on every other one.
 * Two counters advance by a fixed amount per update or picture, whatever its length: the update counter 0x8007BFF8 (blinks, short
 * waits) and the two phases of 0x8005623c (+2 each picture). On a 1-VBlank one they advance by half as much.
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
constexpr uint32_t kVBlanks = 0x8007C02Cu; /* VBlanks counted */
constexpr uint32_t kAnimStep = 0x80057970u, kSrlv = 0x01C52806u; /* srlv $a1,$a1,$t6 */
constexpr uint32_t kCountStore = 0x80038CB4u, kLuiAt = 0x3C018008u; /* $v0 = update counter + 1, not yet stored */
constexpr uint32_t kPhaseStore = 0x8005628Cu, kSwPhase = 0xAC22C128u; /* $v0, $v1 = the two phases + 2, not yet stored */
constexpr uint32_t kFlipWaits[] = {
    0x8001E22Cu, 0x8001E260u, 0x80020F14u, 0x80020F48u, 0x800212E4u, 0x80021318u, 0x80021FC4u, 0x80021FF8u, 0x80023010u, 0x80023044u,
    0x80023548u, 0x8002357Cu, 0x80023B0Cu, 0x80023B40u, 0x80023D00u, 0x80023D34u, 0x800240FCu, 0x80024130u, 0x8005A1E8u};

/* The debug command "spyro_smooth 0|1" compares both in one run of a test. */
std::atomic<int> paused_by_test{0};

bool fast() { return !paused_by_test.load(std::memory_order_relaxed) && psx_mod_read_word(kState) == 0; }

/* The value taken when the count is under 2 is $s1, which main sets once before its loop. */
void delta_floor(CPUState* cpu, uint32_t) {
    const bool f = fast();
    cpu->gpr[17] = f ? 1u : 2u;
    psx_mod_set_guest_cycle_scale_gate(f ? 1 : 0);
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
    if (cpu->gpr[14] == 0u && psx_mod_read_word(kDelta) == 1u)
        cpu->gpr[5] = (cpu->gpr[5] + (psx_mod_read_word(kVBlanks) & 1u)) >> 1;
}

void update_count(CPUState* cpu, uint32_t) {
    if (psx_mod_read_word(kDelta) == 1u && !(psx_mod_read_word(kVBlanks) & 1u)) cpu->gpr[2] -= 1u;
}

void phases(CPUState* cpu, uint32_t) {
    if (psx_mod_read_word(kDelta) != 1u) return;
    cpu->gpr[2] = (cpu->gpr[2] - 1u) & 0xFFFu;
    cpu->gpr[3] = (cpu->gpr[3] - 1u) & 0xFFFu;
}

int command(const char* args, char* reply, int cap) {
    paused_by_test = args && std::strcmp(args, "0") == 0;
    std::snprintf(reply, static_cast<size_t>(cap), "spyro_smooth %s", paused_by_test ? "off" : "on");
    return 0;
}

bool register_all() {
    bool ok = psx_mod_register_instruction_plugin(kId, kDeltaFloor, kSlti2, delta_floor);
    ok = psx_mod_register_instruction_plugin(kId, kAnimStep, kSrlv, anim_step) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kCountStore, kLuiAt, update_count) && ok;
    ok = psx_mod_register_instruction_plugin(kId, kPhaseStore, kSwPhase, phases) && ok;
    for (uint32_t at : kFlipWaits) ok = psx_mod_register_instruction_plugin(kId, at, kSlti2, flip_wait) && ok;
    return psx_mod_register_command("spyro_smooth", command) && ok;
}

const bool registered = register_all();

}  // namespace
