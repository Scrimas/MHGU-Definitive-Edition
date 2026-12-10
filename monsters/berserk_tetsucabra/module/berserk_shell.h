/* berserk_shell.h: Berserk Tetsucabra's own shell classes on GU's uShellEnemy (berserk_shell.c; Dalamadur's way,
 * monsters/dalamadur/module/dala_shell.c, copied, not shared: their resource is Dalamadur's family). */
#ifndef BERSERK_SHELL_H
#define BERSERK_SHELL_H
#include <stdint.h>
#include "game.h"

#define BT_IS(p)       ((p) && FIELD(uint16_t, (p), EN_ID) == BERSERK_TETSUCABRA_EM_ID)
#define BT_SHELL_FID   0x10ed9u   /* its shell family em066_01_shell16 (tools/build_berserk_arc.py BLAST_FID, asserted) */
/* the family's HDS entries (= HTS groups), tools/build_berserk_arc.py BLAST_ENTRIES in this order */
enum {
    BT_HDS_003_196, BT_HDS_003_197, BT_HDS_003_198,         /* 4U uShell003 records 196 / 197 / 198 */
    BT_HDS_033_2, BT_HDS_033_3, BT_HDS_033_4, BT_HDS_033_5, /* 4U uShell033 kinds 2..5: records 8 / 10 / 4 / 5 */
    BT_HDS_013_27, BT_HDS_013_28,                           /* 4U uShell013 subtypes 27 / 28: records 16 / 17 */
    BT_HDS_001_55,                                          /* 4U uShell001 record 55: its thrown rock (berserk_throw.c) */
    BT_HDS_003_254,                                         /* 4U uShell003 record 254: the lying rock's blast */
    BT_HDS_005_5,                                           /* 4U uShell005 record 5: its slam's tremor (7/13) */
    BT_HDS_N
};

/* GU uShellEnemy (monsters/dalamadur/module/dala_shell.h, C there) */
#define BT_SH_STATE    0xc
#define BT_SH_DT       28
#define BT_SH_POS      0x40
#define BT_SH_ANGLES   0xfe8
#define BT_SH_POS2     0x1000
#define BT_SH_AREA     0x1054
#define BT_SH_PARAM    0x136c
#define BT_SH_ATK0     0x13a8
#define BT_SH_HURT     0x1518     /* its hurt volume (GU 0x1699bc ctor / 0x169b08 set-up = 4U 0xbdc1f8 at shell +0x200):
                                     +5 on, +6 hit (255 = none) [4U +0x205 / +0x206], +0x20 the hit point [4U +544] */
#define BT_SH_BASE     0x15d0u    /* SIZE_uShellEnemy */
/* the framework's own fields (berserk_shell.c), then each class's from BT_F_CLASS */
#define BT_F_SERIAL    (BT_SH_BASE + 0x00)   /* u32 */
#define BT_F_START     (BT_SH_BASE + 0x04)   /* float[3] position at the post */
#define BT_F_ANG       (BT_SH_BASE + 0x10)   /* u32[3] x / y / z u16 angles at the post [4U +0x110 / +0x114 / +0x118] */
#define BT_F_AREA      (BT_SH_BASE + 0x1c)   /* u8 */
#define BT_F_KILLED    (BT_SH_BASE + 0x1d)   /* u8: its kill ran */
#define BT_F_CLASS     (BT_SH_BASE + 0x20)

typedef struct bt_cls {
    MtDTI dti;
    uint32_t dti_vt[2 + 3];
    uint32_t vt[2 + 83];
    uint8_t registered;
    const char *name;
    uint32_t size;                 /* whole object */
    int (*setup)(void *self);      /* after GU's base set-up (position, angles, area set); 0 = refuse */
    void (*frame)(void *self);     /* every frame after GU's base move, while live */
    void (*kill)(void *self);      /* once, before GU's base kill (and at a delete without a kill) */
} bt_cls_t;

void *bt_shell_new(bt_cls_t *c);
/* param, resource BT_SHELL_FID, set-up, unit + shell manager; 0 = dropped (the object is deleted) */
int bt_shell_start(void *shell, void *owner, const float *pos, const uint32_t *ang, uint32_t area, const char *what);
void *bt_owner(void *shell);
int bt_live(void *shell);
void bt_end(void *shell);                                  /* its kill slot: the effects go, then GU's base kill */
int bt_arm(void *shell, uint32_t hds, uint32_t a, uint32_t b);   /* slot 80 = 4U 0x9ab120 (record, its arm values) */
int bt_window_on(void *shell);                             /* attack slot 0 still active (its +5 byte, 4U +0x16d) */
void bt_hurt_on(void *shell, uint32_t bdd);                /* GU 0x4a2240(shell, bodydata i, 1) = 4U 0xbdc1f8 + flag */
void bt_hurt_off(void *shell);                             /* 4U +0x206 = 255, +0x205 = 0 */
void *bt_efx_on(void *owner, uint32_t id, void *unit);     /* PEL list-2 record `id` following the unit */
void *bt_efx_at(void *owner, uint32_t id, const float *pos);   /* placed once at pos */
/* placed once at pos, turned by u32 angles (x, yaw, z; 16-bit units) and scaled: 4U's point post 0xc08628 with the request's
 * rotation (+0x38) and scale (+0x48), e.g. its rock blast 1/85 (berserk_rock.c) */
void *bt_efx_at_rs(void *owner, uint32_t id, const float *pos, const uint32_t *ang, float scale);
int bt_efx_alive(void *eff);
void bt_efx_stop(void *eff);
void bt_efx_kill(void *eff);                               /* at once (Dalamadur's dala_efx_kill, mode 1) */
void bt_snd(void *owner, uint32_t id, const float *pos, uint32_t area);   /* 4U 0x312484 = GU 0x4efb98 */
float bt_ground(void *shell, const float *pos, uint8_t *hit);  /* 4U 0x2bad24 from y + 400 down to y - 400 */
float bt_ground_w(void *shell, const float *pos, float win, uint8_t *hit);
int bt_wall(void *shell, const float *to, const float *from, float *out);   /* 4U 0x2b96e4(.., mask 32, ..) = GU 0x1838fc: 1 on a hit at out */   /* the same, from y + win down to y - win */
void bt_quake(void *owner, void *shell, uint32_t id, const float *pos);  /* 4U 0xbfd568 when in the player's area */
void bt_rot_x(float *v, uint32_t a);                        /* 4U 0xaad560 / 0xaad5b0 / 0xaad5fc, u16 angles */
void bt_rot_y(float *v, uint32_t a);
void bt_rot_z(float *v, uint32_t a);

/* the family's bodydata (tools/build_berserk_arc.py U033_BDD): 0 / 1 the rolling boulders', 2 the lying rock's (4U 0x102e724) */
#define BT_BDD_ROCK    2u

/* berserk_blast.c: 4U uShell003 subtypes 196 / 197 / 198 / 254 at pos in an area (4U: the poster's area, +0x130) */
int berserk_blast3(void *owner, const float *pos, uint32_t sub);
int berserk_blast3_area(void *owner, const float *pos, uint32_t sub, uint32_t area);
#endif
