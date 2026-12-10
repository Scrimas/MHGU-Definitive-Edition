/* berserk_shell.c: the framework of Berserk Tetsucabra's own shell classes (berserk_blast.c: 4U uShell003; berserk_boulder.c:
 * 4U uShell033 / uShell013). C = read in code, S = strong, G = guess.
 * GU (C, monsters/dalamadur/module/dala_shell.c): a class = a copy of uShellEnemy's vtable with its own delete / DTI /
 * move / set-up / kill slots and its own MtDTI; its resource is its own shell family (def BT_SHELL_FID,
 * tools/build_berserk_arc.py blast_family), armed through slot 80 with one of the family's HDS entries. The request is
 * Dalamadur's: the 64-B param (live-shell bound, owner, the owner's record position / angles), set-up, unit line 18,
 * the shell manager. Effects are PEL list-2 code records of its own PEL (CODE_FX), posted on the shell or at a point
 * (Dalamadur's dala_efx.c post_full); sounds are its own requests at a point (4U 0x312484 = GU 0x4efb98).
 * The ground is GU 0x183ad0 (= 4U 0x2bad24, the same argument list: Gogmazios' em089_shell016.c); the camera shake at a
 * point is GU 0x49eac(owner, id, pos, 0) after the player-area test (Gogmazios' em089_shell016.c: 4U 0xbfe98c; 4U's
 * boulder calls its neighbour 0xbfd568(mgr, id, pos), S: the same quake table).
 * Multiplayer: every machine posts and runs its own copies from its own monster's frames, as GU's shells (no net send).
 * All addresses through MAIN / FN. Logs: "btport: shell". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "berserk_shell.h"
#include "efx.h"

#define VT_uShellEnemy_SLOTS 83
#define DTI_uShellEnemy      ((MtDTI *)MAIN(0x188ee88))
#define VT_uShellEnemy       MAIN(0x175b268)
#define DTIVT_uShellEnemy    MAIN(0x175b3bc)
#define uShellEnemy_ctor     FN(ctor_t, 0x43b3f8)
#define uShellEnemy_dtor     FN(ctor_t, 0x43b488)
typedef void (*shell_res_t)(void *self, void *res);
#define uShell_setResource   FN(shell_res_t, 0x4a1c84)
typedef int (*shell_hashit_t)(void *self);
#define uShell_hasHitData    FN(shell_hashit_t, 0x4a2744)
typedef void *(*file_res_t)(void *unused, uint32_t file_id);
#define fileResource         FN(file_res_t, 0x152960)
typedef void (*unit_add_t)(void *mgr, uint32_t line, void *unit, uint32_t a, uint32_t b);
#define unitAdd              FN(unit_add_t, 0xc067ec)
typedef void (*shell_mgr_add_t)(void *mgr, void *shell);
#define shellMgrAdd          FN(shell_mgr_add_t, 0x48c6c8)
typedef int (*shell_setup_t)(void *self, void *param);
#define uShellEnemy_setup    FN(shell_setup_t, 0x43b4bc)
typedef void (*shell_fn_t)(void *self);
#define uShell_move          FN(shell_fn_t, 0x4a2304)
#define uShell_kill          FN(shell_fn_t, 0x4a247c)
typedef uint32_t (*shell_flags_t)(void *self);
#define uShell_colFlags      FN(shell_flags_t, 0x4a2a8c)   /* = 4U 0x9aad8c */
#define SHELL_MGR            (*(uint8_t **)MAIN(0x1892550))
#define UNIT_MGR             (*(void **)MAIN(0x2126f48))
#define COL_MGR              (*(void **)MAIN(0x21270e0))
#define DTI_PARAM            ((MtDTI *)MAIN(0x188cb88))
#define VT_PARAM             MAIN(0x17556a0)
#define ZERO_VEC             MAIN(0x191e850)
#define SHELL_ROW            175u       /* the param's row, as Dalamadur's (dala_shell.h DALA_SHELL_ID); the resource is set */
#define SHELL_MAX_LIVE       144
#define SHELL_LIVE_LIST      0x6d8c
#define SLOT_DEL             1
#define SLOT_DTI             5
#define SLOT_MOVE            9
#define SLOT_KILL            16
#define SLOT_SETUP           79
#define SLOT_ARM_ATTACK      80
#define ATK_F14              0x14
typedef void *(*efx_post_t)(void *self, uint32_t mode, uint32_t id, void *req);
#define efx_post_u           FN(efx_post_t, 0x6ff74)
typedef void (*efx_req_t)(void *req);
#define efx_req_ctor         FN(efx_req_t, 0x40b10)
#define efx_req_dtor         FN(efx_req_t, 0x40b50)
typedef void (*efx_stop_t)(void *eff, uint32_t now);
#define efx_stop_fn          FN(efx_stop_t, 0x32a400)
#define REQ_FLAGS            0x1c
#define REQ_POS              0xc0
#define REQ_TARGET           0xd0
#define VT_ATTACH            0x130
#define SND_MGR              (*(void **)MAIN(0x1896f5c))
typedef void *(*snd_pos_t)(void *mgr, uint32_t id, void *owner, const float *pos, uint32_t area, int32_t m2);
#define snd_req_pos          FN(snd_pos_t, 0x4efb98)
typedef float (*ground_y_t)(void *mgr, const float *pos, const float *ref, uint32_t area, uint8_t *hit, void *info,
                            uint32_t flags);
#define groundY              FN(ground_y_t, 0x183ad0)
typedef void (*cam_shake_pos_t)(void *owner, uint32_t id, const float *pos, uint32_t zero);
#define camShakePos          FN(cam_shake_pos_t, 0x49eac)
typedef uint32_t (*player_area_t)(void);
#define playerArea           FN(player_area_t, 0x4971c)

#define N_CLS 5
static bt_cls_t *s_cls[N_CLS];
static uint32_t s_ncls, s_serial;

static bt_cls_t *cls_of(void *self)
{
    uint32_t vt = self ? FIELD(uint32_t, self, 0) : 0;
    for (uint32_t i = 0; i < s_ncls; i++)
        if (vt == (uint32_t)&s_cls[i]->vt[2]) return s_cls[i];
    return 0;
}

static void *alloc_dti(MtDTI *dti, uint32_t size)
{
    void *a = get_allocator(dti);
    void *(*alloc)(void *, uint32_t, uint32_t, uint32_t) = (*(void ***)a)[0x20 / 4];
    return alloc(a, size, 16, dti->w[7]);
}

static void run_kill(bt_cls_t *c, void *self)
{
    if (FIELD(uint8_t, self, BT_F_KILLED)) return;
    FIELD(uint8_t, self, BT_F_KILLED) = 1;
    if (c && c->kill) c->kill(self);
}

static void s_delete(void *self)
{
    bt_cls_t *c = cls_of(self);
    run_kill(c, self);
    uShellEnemy_dtor(self);
    void *a = get_allocator(&c->dti);
    void (*release)(void *, void *) = (*(void ***)a)[0x34 / 4];
    release(a, self);
}

static MtDTI *s_dti(void *self) { return &cls_of(self)->dti; }

static void s_move(void *self)
{
    uShell_move(self);
    bt_cls_t *c = cls_of(self);
    if (bt_live(self) && c && c->frame) c->frame(self);
}

static int s_setup(void *self, void *param)
{
    if (uShellEnemy_setup(self, param) != 1) return 0;
    FIELD(uint8_t, self, BT_SH_AREA) = FIELD(uint8_t, self, BT_F_AREA);
    for (int i = 0; i < 3; i++)
        FIELD(float, self, BT_SH_POS + 4 * i) = FIELD(float, self, BT_SH_POS2 + 4 * i) = FIELD(float, self, BT_F_START + 4 * i);
    bt_cls_t *c = cls_of(self);
    return c && c->setup ? c->setup(self) : 1;
}

static void s_kill(void *self)
{
    run_kill(cls_of(self), self);
    uShell_kill(self);
}

static void *new_obj(bt_cls_t *c)
{
    void *mem = alloc_dti(&c->dti, c->size);
    if (!mem) return 0;
    uShellEnemy_ctor(mem);
    FIELD(uint32_t, mem, 0) = (uint32_t)&c->vt[2];
    for (uint32_t o = BT_SH_BASE; o < c->size; o++) FIELD(uint8_t, mem, o) = 0;
    FIELD(uint32_t, mem, BT_F_SERIAL) = ++s_serial;
    return mem;
}

static void *s_new(MtDTI *dti)
{
    for (uint32_t i = 0; i < s_ncls; i++)
        if (dti == &s_cls[i]->dti) return new_obj(s_cls[i]);
    return 0;
}

static void cls_register(bt_cls_t *c)
{
    const uint32_t *base_vt = (const uint32_t *)VT_uShellEnemy;
    for (int i = 0; i < 2 + VT_uShellEnemy_SLOTS; i++) c->vt[i] = base_vt[i - 2];
    c->vt[2 + SLOT_DEL] = (uint32_t)s_delete;
    c->vt[2 + SLOT_DTI] = (uint32_t)s_dti;
    c->vt[2 + SLOT_MOVE] = (uint32_t)s_move;
    c->vt[2 + SLOT_SETUP] = (uint32_t)s_setup;
    c->vt[2 + SLOT_KILL] = (uint32_t)s_kill;
    const uint32_t *base_dvt = (const uint32_t *)DTIVT_uShellEnemy;
    for (int i = 0; i < 2 + 3; i++) c->dti_vt[i] = base_dvt[i - 2];
    c->dti_vt[2 + 2] = (uint32_t)s_new;
    MtDTI_ctor(&c->dti, c->name, DTI_uShellEnemy, c->size, 0, 0, 0);
    c->dti.w[0] = (uint32_t)&c->dti_vt[2];
    c->registered = 1;
    if (s_ncls < N_CLS) s_cls[s_ncls++] = c;
    logf("btport: shell class %s DTI %x id %x size %x, resource file %x", c->name, (uint32_t)&c->dti, c->dti.w[7], c->size,
         BT_SHELL_FID);
}

void *bt_shell_new(bt_cls_t *c)
{
    if (!c->registered) cls_register(c);
    return new_obj(c);
}

/* the 64-B shell param (dala_shell.c dala_shell_param: live-shell bound, owner, its record's position / angles) */
static void *make_param(void *owner, const char *what)
{
    static uint32_t s_fail;
    uint8_t *mgr = SHELL_MGR;
    if (!owner || !mgr) return 0;
    uint32_t n = 0;
    for (int i = 0; i < SHELL_MAX_LIVE; i++) {
        uint8_t *u = FIELD(uint8_t *, mgr, SHELL_LIVE_LIST + 4 * i);
        if (u && (FIELD(uint32_t, u, BT_SH_STATE) & 7) - 1 < 2) n++;
    }
    if (n >= SHELL_MAX_LIVE) {
        if (++s_fail <= 10) logf("btport: shell %s dropped: %u live shells", what, n);
        return 0;
    }
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    uint8_t *param = alloc_dti(DTI_PARAM, 64);
    if (!param) return 0;
    for (int i = 0; i < 64; i += 4) FIELD(uint32_t, param, i) = 0;
    FIELD(uint32_t, param, 0) = VT_PARAM;
    FIELD(uint32_t, param, 4) = SHELL_ROW;
    FIELD(void *, param, 0xc) = owner;
    FIELD(uint32_t, param, 0x10) = FIELD(uint32_t, rec, 0x40);
    FIELD(uint32_t, param, 0x14) = FIELD(uint32_t, rec, 0x5b4);
    FIELD(uint32_t, param, 0x18) = FIELD(uint32_t, rec, 0x48);
    const uint32_t *zv = (const uint32_t *)ZERO_VEC;
    FIELD(uint32_t, param, 0x20) = zv[0]; FIELD(uint32_t, param, 0x24) = zv[1]; FIELD(uint32_t, param, 0x28) = zv[2];
    FIELD(uint32_t, param, 0x30) = FIELD(uint32_t, owner, 0xfe8);
    FIELD(uint32_t, param, 0x34) = FIELD(uint32_t, owner, 0xfec);
    FIELD(uint32_t, param, 0x38) = FIELD(uint32_t, owner, 0xff0);
    FIELD(uint16_t, param, 0x3c) = 0xffff;
    return param;
}

int bt_shell_start(void *shell, void *owner, const float *pos, const uint32_t *ang, uint32_t area, const char *what)
{
    static uint32_t s_f;
    if (!shell) return 0;
    void *param = make_param(owner, what);
    if (!param) { VCALL0(shell, SLOT_DEL); return 0; }
    for (int i = 0; i < 3; i++) {
        FIELD(float, shell, BT_F_START + 4 * i) = pos[i];
        FIELD(uint32_t, shell, BT_F_ANG + 4 * i) = ang ? ang[i] : 0;
    }
    FIELD(uint8_t, shell, BT_F_AREA) = (uint8_t)area;
    uShell_setResource(shell, fileResource(0, BT_SHELL_FID));
    shell_setup_t setup = (shell_setup_t)((*(uint32_t **)shell)[SLOT_SETUP]);
    if (setup(shell, param) != 1) {
        if (++s_f <= 20) logf("btport: shell %s %u: set-up refused, nothing posted", what, FIELD(uint32_t, shell, BT_F_SERIAL));
        VCALL0(shell, SLOT_DEL);
        return 0;
    }
    unitAdd(UNIT_MGR, 18, shell, 0, 0);
    shellMgrAdd(SHELL_MGR, shell);
    return 1;
}

void *bt_owner(void *shell) { void *p = FIELD(void *, shell, BT_SH_PARAM); return p ? FIELD(void *, p, 0xc) : 0; }
int bt_live(void *shell) { return shell && (FIELD(uint32_t, shell, BT_SH_STATE) & 7) - 1 < 2; }
void bt_end(void *shell) { VCALL0(shell, SLOT_KILL); }

int bt_arm(void *shell, uint32_t hds, uint32_t a, uint32_t b)
{
    if (uShell_hasHitData(shell) != 1) {
        static uint32_t s_n;
        if (++s_n <= 5) logf("btport: shell %u: resource has no hit data (family %x not loaded?), no hit",
                             FIELD(uint32_t, shell, BT_F_SERIAL), BT_SHELL_FID);
        return 0;
    }
    typedef void (*arm_t)(void *, uint32_t, int32_t, int32_t, uint32_t, uint32_t, uint32_t, float);
    arm_t arm = (arm_t)((*(uint32_t **)shell)[SLOT_ARM_ATTACK]);
    arm(shell, 0, (int32_t)hds, -1, a, b, 0xffff, FIELD(float, shell, BT_SH_ATK0 + ATK_F14));
    return 1;
}

int bt_window_on(void *shell) { return FIELD(uint8_t, shell, BT_SH_ATK0 + 5) != 0; }

/* GU's uShell base 0x4a2240(this, i, flag): its def's bodydata i (0x48aab0) into its hurt volume (0x169b08(this + 0x1518,
 * .., 2, this, flag)), as GU's boulder shell16 (0x409084, flag 1); 4U 0xbdc1f8(this + 0x200, record, 2, this, 0), then
 * +0x236 |= 1 (the same flag byte +0x36) */
typedef void (*hurt_setup_t)(void *self, uint32_t i, uint32_t flag);
#define uShell_hurtSetup     FN(hurt_setup_t, 0x4a2240)
void bt_hurt_on(void *shell, uint32_t bdd) { uShell_hurtSetup(shell, bdd, 1); }
void bt_hurt_off(void *shell)
{
    FIELD(uint8_t, shell, BT_SH_HURT + 6) = 255;
    FIELD(uint8_t, shell, BT_SH_HURT + 5) = 0;
}

static void *post(void *owner, uint32_t id, void *unit, const float *pos)
{
    uint32_t buf[0x100 / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    efx_req_ctor(req);
    if (unit) {
        typedef void *(*attach_t)(void *);
        FIELD(void *, req, REQ_TARGET) = ((attach_t)((*(uint32_t **)unit)[VT_ATTACH / 4]))(unit);
        FIELD(uint32_t, req, REQ_FLAGS) |= 3u;
        for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = FIELD(float, unit, BT_SH_POS + 4 * i);
        FIELD(float, req, REQ_POS + 12) = 0.0f;
        FIELD(void *, req, 0x4) = unit;
        FIELD(uint8_t, req, 0xc) = FIELD(uint8_t, unit, BT_SH_AREA);
    }
    if (pos) {
        FIELD(uint32_t, req, REQ_FLAGS) |= 1u;
        for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = pos[i];
        FIELD(float, req, REQ_POS + 12) = 0.0f;
    }
    void *eff = efx_post_u(owner, 2, id, req);
    efx_req_dtor(req);
    static uint32_t s_n;
    if (++s_n <= 60) logf("btport: shell efx %u%s -> %x%s", id, unit ? " on the shell" : " at a point", (uint32_t)eff,
                          eff ? "" : " (no PEL record: build_berserk_arc.py CODE_FX)");
    return eff;
}
void *bt_efx_on(void *owner, uint32_t id, void *unit) { return owner && unit ? post(owner, id, unit, 0) : 0; }
/* at a point with no target: the core's efx_world (GU 0x53b500 without the owner's attach) with a world-tail record.
 * Until 0.3.3 this went through 0x6ff74 like the posts on a shell, which attaches a post without a target to the
 * monster's model: the user's test 2026-12-06 saw the rolling boulder's burst at its body (module/efx.h) */
void *bt_efx_at(void *owner, uint32_t id, const float *pos)
{
    void *eff = owner && pos ? efx_world(owner, id, pos, 0) : 0;
    static uint32_t s_n;
    if (++s_n <= 30 && pos)
        logf("btport: shell efx %u at the point %d %d %d -> %x", id, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2],
             (uint32_t)eff);
    return eff;
}
/* the same with a rotation and a scale (C for the request: GU's body field-override bits of req+0x14, bit 1 = rotation in degrees at
 * req+0x30, bit 30 = scale multiplier at req+0x40, monsters/gogmazios/module/em089_efx.c; the post itself is the core's efx_world:
 * GU 0x53b500 with the monster's PEL u and its tied sounds, not attached). 4U 0xc08628 takes the rotation as radians from the angles
 * (2 pi / 65536 per unit, 0x74a940..) and the monster's model scale */
typedef void *(*unit_efx_post_t)(void *unit, void *pel, uint32_t mode, uint32_t id, void *req, void *tied);
#define unitEfxPost          FN(unit_efx_post_t, 0x53b500)
#define REQ_FIELDS           0x14
#define REQ_ROT              0x30
#define REQ_SCALE            0x40
#define BIT_ROT              2u
#define BIT_SCALE            0x40000000u
#define EN_PEL_U             0xb624
#define EN_PEL_SE            0xb628
void *bt_efx_at_rs(void *owner, uint32_t id, const float *pos, const uint32_t *ang, float scale)
{
    uint32_t buf[0x100 / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    if (!owner || !pos) return 0;
    if (FIELD(uint8_t, owner, EN_ACT_CAT) == 12 && FIELD(uint8_t, owner, EN_ACT_NUM) == 255) return 0;   /* as efx_world (0x6ff94) */
    efx_req_ctor(req);
    FIELD(uint32_t, req, REQ_FLAGS) |= 1u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = pos[i];
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    if (ang) {
        FIELD(uint32_t, req, REQ_FIELDS) |= BIT_ROT;
        for (int i = 0; i < 3; i++) FIELD(float, req, REQ_ROT + 4 * i) = (float)(ang[i] & 0xffffu) * (360.0f / 65536.0f);
        FIELD(float, req, REQ_ROT + 12) = 0.0f;
    }
    FIELD(uint32_t, req, REQ_FIELDS) |= BIT_SCALE;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_SCALE + 4 * i) = scale;
    FIELD(float, req, REQ_SCALE + 12) = 0.0f;
    void *eff = unitEfxPost(owner, FIELD(void *, owner, EN_PEL_U), 2u, id, req, FIELD(void *, owner, EN_PEL_SE));
    efx_req_dtor(req);
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("btport: shell efx %u at the point %d %d %d, yaw %u, scale %d/1000 -> %x%s", id, (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], ang ? ang[1] & 0xffffu : 0u, (int32_t)(scale * 1000.0f), (uint32_t)eff,
             eff ? "" : " (no PEL record: build_berserk_arc.py CODE_FX)");
    return eff;
}
int bt_efx_alive(void *eff) { return eff && (FIELD(uint32_t, eff, 0xc) & 7) - 1 < 2; }
void bt_efx_stop(void *eff) { if (bt_efx_alive(eff)) efx_stop_fn(eff, 0); }
void bt_efx_kill(void *eff) { if (bt_efx_alive(eff)) efx_stop_fn(eff, 1); }

void bt_snd(void *owner, uint32_t id, const float *pos, uint32_t area)
{
    void *m = SND_MGR;
    if (m && owner) snd_req_pos(m, id, owner, pos, area, -2);
}

float bt_ground(void *shell, const float *pos, uint8_t *hit)
{
    return bt_ground_w(shell, pos, 400.0f, hit);
}

float bt_ground_w(void *shell, const float *pos, float win, uint8_t *hit)
{
    float from[4] = {pos[0], pos[1] + win, pos[2], 0.0f}, to[4] = {pos[0], pos[1] - win, pos[2], 0.0f};
    uint32_t info[32];
    uint8_t h = 0;
    void *col = COL_MGR;
    float y = col ? groundY(col, from, to, FIELD(uint8_t, shell, BT_SH_AREA), &h, info, uShell_colFlags(shell) | 0x1000000u)
                  : pos[1];
    if (hit) *hit = col ? h : 0;
    return y;
}

/* 4U 0x2b96e4(col, to, from, area, out, info, 32, 0x9aad8c(this)) = GU 0x1838fc (Dalamadur's mapSegment, dala_shell001.c);
 * the info block is not passed (GU's layout not checked, as Dalamadur) */
typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment           FN(map_segment_t, 0x1838fc)
int bt_wall(void *shell, const float *to, const float *from, float *out)
{
    float a[4] = {to[0], to[1], to[2], 0.0f}, b[4] = {from[0], from[1], from[2], 0.0f}, o[4] = {0, 0, 0, 0};
    void *col = COL_MGR;
    uint32_t r = col ? mapSegment(col, a, b, FIELD(uint8_t, shell, BT_SH_AREA), o, 0, 32, uShell_colFlags(shell)) : 0;
    if (r && out) { out[0] = o[0]; out[1] = o[1]; out[2] = o[2]; }
    return r != 0;
}

void bt_quake(void *owner, void *shell, uint32_t id, const float *pos)
{
    if (owner && playerArea() == FIELD(uint8_t, shell, BT_SH_AREA)) camShakePos(owner, id, pos, 0);
}

static void sc(uint32_t a, float *s, float *c)
{
    float r = (float)(a & 0xffffu) * (6.28318531f / 65536.0f);
    *s = sinf_gu(r); *c = cosf_gu(r);
}
void bt_rot_x(float *v, uint32_t a) { float s, c; sc(a, &s, &c); float y = v[1], z = v[2]; v[1] = c * y - s * z; v[2] = s * y + c * z; }
void bt_rot_y(float *v, uint32_t a) { float s, c; sc(a, &s, &c); float x = v[0], z = v[2]; v[0] = c * x + s * z; v[2] = c * z - s * x; }
void bt_rot_z(float *v, uint32_t a) { float s, c; sc(a, &s, &c); float x = v[0], y = v[1]; v[0] = c * x - s * y; v[1] = s * x + c * y; }
