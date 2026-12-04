/* em004_01.h: Ruby Basarios' module, shared by em004_01_shell.c (his rock / crystal shell class, effects, sounds, mining points, the
 * 7/81 shots) and em004_01_moves.c (the per-frame move driver: volley, rock throw, charge rocks, 7/8, 7/87, the action log). C = read in
 * code, S = strong, G = guess; the facts are in each file's comments and notes/plan.md. */
#pragma once
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define DTI_uShellEnemy    ((MtDTI *)MAIN(0x188ee88))
#define VT_uShellEnemy     MAIN(0x175b268)      /* object vtable address point */
#define DTIVT_uShellEnemy  MAIN(0x175b3bc)      /* DTI vtable address point */
#define VT_SLOTS           83
#define SIZE_uShellEnemy   0x15d0u
#define uShellEnemy_ctor   FN(ctor_t, 0x43b3f8)
#define uShellEnemy_dtor   FN(ctor_t, 0x43b488)
typedef int (*shell_setup_t)(void *self, void *param);
#define uShellEnemy_setup  FN(shell_setup_t, 0x43b4bc)
typedef void (*shell_fn_t)(void *self);
#define uShell_move        FN(shell_fn_t, 0x4a2304)
#define uShell_kill        FN(shell_fn_t, 0x4a247c)
typedef void (*shell_res_t)(void *self, void *res);
#define uShell_setResource FN(shell_res_t, 0x4a1c84)
typedef int (*selfInt_t)(void *self);
#define uShell_hasHitData  FN(selfInt_t, 0x4a2744)
typedef void *(*file_res_t)(void *unused, uint32_t file_id);
#define fileResource       FN(file_res_t, 0x152960)
typedef void (*unit_add_t)(void *mgr, uint32_t line, void *unit, uint32_t a, uint32_t b);
#define unitAdd            FN(unit_add_t, 0xc067ec)
typedef void (*shell_mgr_add_t)(void *mgr, void *shell);
#define shellMgrAdd        FN(shell_mgr_add_t, 0x48c6c8)
#define SHELL_MGR          (*(uint8_t **)MAIN(0x1892550))
#define UNIT_MGR           (*(void **)MAIN(0x2126f48))
#define DTI_PARAM          ((MtDTI *)MAIN(0x188cb88))   /* cSetupParamEmBase01 */
#define VT_PARAM           MAIN(0x17556a0)
#define SHELL_MAX_LIVE     144
#define SHELL_LIVE_LIST    0x6d8c
enum { SLOT_DEL = 1, SLOT_DTI = 5, SLOT_MOVE = 9, SLOT_KILL = 16, SLOT_SETUP = 79, SLOT_ARM = 80 };
#define SH_STATE    0xc         /* u32 unit state (& 7: 1 / 2 = alive) */
#define SH_DT       28          /* float frames this tick [4U +20] */
#define SH_POS      0x40        /* float[3] [4U +0x100] */
#define SH_ANGLES   0xfe8       /* u32[3] [4U +0x110] */
#define SH_POS2     0x1000      /* capsule end = previous position [4U +0x120] */
#define SH_AREA     0x1054      /* u8 area [4U +0x130] */
#define SH_PARAM    0x136c      /* the param the base set-up stored, owner at +0xc [4U +0x134] */
#define SH_ATK0     0x13a8      /* attack slot 0 [4U +360] */
#define ATK_ACTIVE  0x5         /* u8 the attack is running [4U +0x16d] (S) */
#define ATK_HIT     0x6         /* u8 255 until the attack connects [4U +0x16e] */
#define ATK_F14     0x14        /* float passed to slot 80 */
#define ATK_GROUP   0x34        /* u16 the slot's hit group */
#define ATK_TIME    0x60        /* float window length [4U +448] */

#define SHELL_ROW       107u    /* em 4's shell01 (d316b0: slot 0xcac8) */
#define SHELL_FILE      0x89b9u /* its def */
#define OWNER_SLOT_01   0xcac8
#define HDS_SHOT        2u      /* build_em004_01_arc.py shell_data (asserted there) */
#define HDS_BLAST       3u
#define FX_FLIGHT       4300u   /* PEL list 2: em039_006, rides its unit */
#define FX_IMPACT       4301u   /* PEL list 2: em039_001, placed once */
#define FX_LAUNCH       4302u   /* em039_201, placed once: the volley launcher's flash (0x8081b0) */
#define FX_IMPACT33     4303u   /* em039_200, placed once: kind 33 lands */
#define FX_IMPACT50     4304u   /* em039_205, placed once: kind 50 lands */
#define FX_CRYSTAL      4305u   /* em039_003 x (1.2, 1.0, 1.2), rides the crystal (uShell032 init 0xc7f2c0, subtype 1) */
#define FX_SHATTER      4306u   /* em039_204, placed once: the crystal's end (0xc7f4bc, subtype 1) */
#define FX_IMPACT16     4307u   /* em039_005, placed once: kind 16 lands (0x10278d8 row 16 = (49, 28)) */
#define FX_CRYSTAL0     4308u   /* em039_003 x 1.0, rides the crystal (init 0xc7f2c0, subtype 0: no scale) */
#define FX_SHATTER0     4309u   /* em039_004, placed once: the subtype-0 crystal's end (0xc7f4bc: (49, 27)) */
#define GROUP_NEW       0xffffu /* the arm keeps the slot's new group */

#define KIND_SHOT   14
#define KIND_VOLLEY 33          /* the volley's rock (0x803230 -> 0x8081b0) */
#define KIND_LAST   50          /* the volley's one marked rock (r2 = 2): leaves a crystal where it lands on the ground */
#define KIND_BLAST  90
#define KIND_CRYSTAL 132        /* ours: 4U uShell032 subtype 1 (posted by uShell012 kind 50, 0xc624ac) */
#define KIND_MARKED 16          /* the 7/32 7/33 7/43 7/45 throw's one marked rock (0x8036f0 r2 = 1): a crystal where it lands */
#define KIND_CRYSTAL0 133       /* ours: 4U uShell032 subtype 0 (posted by uShell012 kind 16, 0xc6245c) */
#define IS_ROCK(k)  ((k) == KIND_SHOT || (k) == KIND_VOLLEY || (k) == KIND_LAST || (k) == KIND_MARKED)
#define IS_CRYSTAL(k) ((k) == KIND_CRYSTAL || (k) == KIND_CRYSTAL0)
#define SND_IMPACT16 212u       /* 4U 0x1027d28 + 24 x 16: 212 in all three modes; GU em004_00's SRQR 212 = 4U em038's (C) */
#define CRYSTAL_LIFE 600.0f     /* uShell032 ctor 0xc7f6f0: +316 = 600, counted down per frame (slot 23 0xc7f46c) */

#define EN_AREA     0x1054
#define EN_JOINT    140u        /* the launcher's joint */
#define FRAME_FIRE  50.0f

/* our fields after the uShellEnemy object (4U offset in brackets) */
#define J_KIND      (SIZE_uShellEnemy + 0x00)   /* u8 14 / 90 [+0xfd] */
#define J_ARMED     (SIZE_uShellEnemy + 0x01)
#define J_SAW       (SIZE_uShellEnemy + 0x02)   /* u8 blast: the attack has been seen active */
#define J_GROUP     (SIZE_uShellEnemy + 0x04)   /* u16 hit group: the slot's after the arm (shot), the shot's (blast) */
#define J_SERIAL    (SIZE_uShellEnemy + 0x08)
#define J_LIFE      (SIZE_uShellEnemy + 0x0c)   /* float [+620] */
#define J_AGE       (SIZE_uShellEnemy + 0x10)   /* float blast age [+316] */
#define J_EFX       (SIZE_uShellEnemy + 0x14)   /* void * flight effect */
#define J_VEL       (SIZE_uShellEnemy + 0x18)   /* float[3] [+0x140] */
#define J_ACC       (SIZE_uShellEnemy + 0x24)   /* float[3] [+0x150] */
#define J_POS       (SIZE_uShellEnemy + 0x30)   /* float[3] start position */
#define J_POINT     (SIZE_uShellEnemy + 0x3c)   /* s32 crystal: its mining point's handle (-1 = none) [4U +0x26c, s16] */
#define J_SIZE      (SIZE_uShellEnemy + 0x40)
#define J_LIFE0     100.0f      /* 0x10291c8[14] */
#define BLAST_LIFE  200.0f      /* 0xc54e20 */
#define J_LINES     240u

#define V(self, off) (&FIELD(float, self, off))

typedef int (*atFrame_t)(void *self, float f);
#define atFrame     FN(atFrame_t, 0xb0a30)      /* [0x941dbc] */
typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out, void *info, uint32_t mask, uint32_t flags);
#define mapSegment  FN(map_segment_t, 0x1838fc) /* [0x2b96e4] */
typedef uint32_t (*shell_flags_t)(void *self);
#define colFlags    FN(shell_flags_t, 0x4a2a8c) /* [0x9aad8c] */
#define COL_MGR     (*(void **)MAIN(0x21270e0))
/* effects, as Stygian's em057_01_efx.c / Tidal's em068_01_jet.c */
typedef void *(*efx_post_t)(void *self, uint32_t mode, uint32_t rec, void *req);
#define efx_post_u  FN(efx_post_t, 0x6ff74)
typedef void (*efx_stop_t)(void *eff, uint32_t kill);
#define efx_stop    FN(efx_stop_t, 0x32a400)
typedef void *(*unitEfxPost_t)(void *unit, void *pel, uint32_t mode, uint32_t id, void *req, void *tied);
#define unitEfxPost FN(unitEfxPost_t, 0x53b500)
typedef void (*efx_req_t)(void *req);
#define efx_req_ctor FN(efx_req_t, 0x40b10)
#define efx_req_dtor FN(efx_req_t, 0x40b50)
/* sounds, as Dalamadur's dala_shell.c: 4U 0x312484 = GU 0x4efb98 (a one-shot request at a point, owner = the monster) */
typedef void *(*snd_pos_t)(void *mgr, uint32_t id, void *owner, const float *pos, uint32_t area, int32_t m2);
#define snd_req_pos FN(snd_pos_t, 0x4efb98)
#define SND_MGR     (*(void **)MAIN(0x1896f5c))
#define SND_FLIGHT  210u        /* 4U table 0x1027b00[14] = {2, joint 2, 210} (C) */
#define SND_IMPACT  211u        /* 4U table 0x1027d28 + 24 x 14: 211 in all three impact modes (C) */
#define SND_JOINT   2u
#define PEL_U_OBJ   0xb624
#define PEL_SE_OBJ  0xb628
#define REQ_SIZE    0x100u
#define REQ_FLAGS   0x1c
#define REQ_POS     0xc0
#define REQ_TARGET  0xd0
#define VT_ATTACH   0x130


/* em004_01_shell.c */
int em004_01_line_ok(void);                     /* the shared log budget (J_LINES) */
float em004_01_vsqrt(float d);
void em004_01_rot_y(float *v, uint32_t ang);     /* 4U 0xaad5b0 */
void *em004_01_efx_world(void *self, uint32_t id, const float *pos);
void *em004_01_post_shell(void *owner, uint32_t kind, const float *pos, const float *vel, const float *acc, uint32_t group);
void em004_01_snd_pos_joint(void *self);        /* sound 210 at his joint 2 (0x304c34) */
/* em004_01_moves.c */
void em004_01_tick(void *self);                  /* every frame for ID 0x104, before GU's handler (em005_01_diag.c em005_01_act_c) */
