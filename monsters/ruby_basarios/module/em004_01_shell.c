/* em004_01_shell.c (em004_01_shot.c until 0.5.8): his rock / crystal shell class, effects, sounds and mining points, and the two rock shots of Ruby Basarios' G-rank roar 7/81 = MH4U uShell012 subtype 14 (and its landing blast uShell003 subtype 90),
 * as a GU class derived from uShellEnemy (framework of Tidal Najarala's em068_01_jet.c). C = read in code, S = strong, G = guess. 4U = MH4U v1.1,
 * GU = MHGU 1.4. Data: build_em004_01_arc.py shell_data (hit entries HDS_SHOT / HDS_BLAST appended to GU's em004_00 shell01 family) and effects()
 * (PEL list-2 records FX_FLIGHT / FX_IMPACT). notes/plan.md "7/81 shells".
 *
 * 4U (C unless marked):
 * - 7/81 = handler 0x802124(r1 0, r2 1), step 1, every frame: em == 39 and 0x941dbc(this, 50.0) (frame 50 of the current motion) -> the launcher 0x806c94
 *   (this, 14, table 0xfe70d4, i = 0 then 1, stack {4096, 140}). Table rows (shot row, yaw step) = {0, 13} and {0, 14}. Launcher: position = joint 140
 *   (0x93093c); velocity = the shot row 0xfe7104[0] = (0, 12.6, 20.0) turned about Y by 4096 * (1 + step) (u16: 315 and 337.5 degrees, S: the order of the
 *   turns is read, the compass side is not), acceleration (0, -0.8, 0); 0x69ae70 (quest rank) == 4 would make the kind 25 / 26 (GU's quest rank tiers are
 *   1 / 3 / 5, so never: S); post 0x661f6c(mgr, this, kind, &pos, &vel, &acc, 0xffff) = uShell012. 7/81 is chosen only at G rank (the AI table).
 * - uShell012 ctor 0xc636d8 case 0xc63a8c: position = the posted one, angles 0; init 0xc61058 -> 0xc618f8 (the default kinds): velocity and acceleration are
 *   turned about Y by the OWNER's yaw (owner +0x114), life +620 = table 0x10291c8[14] = 100 frames, attack = 0x9ab120(record 13 of 0x1028958, volumes
 *   0x1028904, 31, 2), hit group = the message's 0xffff = a new group per shot (as the Najarala jet), flight effect (group 49, file 29) = em039_006,
 *   sound 210 at the owner's joint 2 (table 0x1027b00[14] = {2, 2, 210}: 0x304c34, a one-shot request at that joint's position).
 * - Per frame 0xc61b80: owner gone -> end. Life -= dt; out: impact effect (49, 25) = em039_001 + sound 211 at the position (0xc62588, mode 0) and the blast
 *   (0xc62918 mode 1: uShell003 subtype 90 at the shot's position with the shot's hit group), state 2. Else: hit byte +0x16e != 255 (it hurt a hunter):
 *   impact (mode 2), NO blast (0xc62918 posts for modes 0 / 1 only), end. Else: window +448 = 100, previous position +0x120 = position, position += v dt +
 *   a dt^2 / 2, v += a dt (0x9ab0a0 / 0x9a94f4), angles from the velocity (pitch +0x110, yaw +0x114), then the ground test 0x2b96e4(map, position, previous,
 *   area, {out, info, mask 16, flags | 0x80}): a hit puts the position at the hit point, impact + blast, end.
 * - Blast, uShell003 subtype 90 (init 0xc544d0, frame 0xc54b04): record 90 of 0x101f230 (volume 71 = a sphere r 220 at the shell, bone 255), 0x9ab120(..., 31, 2),
 *   group = the shot's (+0x19c), no effect, no sound, no motion; it ends when the attack's active byte (+0x16d) is 0 or after 200 frames.
 * GU (C unless marked): family = GU's em004_00 shell01 under its path (row 107 = owner slot 0xcac8 of d316b0 for em 4, def file 0x89b9, DTI of the row
 *   0x1892f08, param class cSetupParamEmBase01); entries 2 / 3 of its hitdata / hitsize are ours. Hit group of a slot: +0x34 (as Najarala's jet).
 * Sounds (0.4.2): 210 / 211 posted through GU 0x4efb98 with the same ids: GU em004_00's SRQR entries 210 / 211 equal 4U em038's in
 *   their bank words (C), so Capcom kept those numbers (what they sound like in game: not heard).
 * Deviations: the effect row's parameter (4U 2 / 1 by ground / wall: not read), the
 *   blast's end by the active byte (S: GU's byte +5 of the attack slot is 4U's +0x16d; logged), shots at the quest-rank-4 kinds 25 / 26 (never reached).
 * Multiplayer: no net test in 4U's handler or class; every machine runs the handler and posts its own shots (as GU's own shells). */
#include "em004_01.h"

float em004_01_vsqrt(float d)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(d));
    return r;
}

static uint32_t atan_u16(float y, float x)
{
    return (uint32_t)(int32_t)(atan2f_gu(y, x) * 10430.378f + 0.5f) & 0xffff;
}

static void sincos_u16(uint32_t a, float *s, float *c)
{
    float r = (float)(a & 0xffff) * 0x1.921fb6p-14f;
    *s = sinf_gu(r);
    *c = cosf_gu(r);
}

/* 4U 0xaad5b0 */
void em004_01_rot_y(float *v, uint32_t ang)
{
    float s, c, x = v[0], z = v[2];
    sincos_u16(ang, &s, &c);
    v[0] = c * x + s * z;
    v[2] = c * z - s * x;
}

static void copy3(float *d, const float *s) { d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; }

static int efx_alive(void *eff) { return eff && (FIELD(uint32_t, eff, 0xc) & 7) - 1 < 2; }
static void efx_finish(void *eff) { if (efx_alive(eff)) efx_stop(eff, 0); }

/* a point post: Stygian's sz_efx_world */
void *em004_01_efx_world(void *self, uint32_t id, const float *pos)
{
    uint32_t buf[REQ_SIZE / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u), *eff;
    if (!self || !pos) return 0;
    if (FIELD(uint8_t, self, EN_ACT_CAT) == 12 && FIELD(uint8_t, self, EN_ACT_NUM) == 255) return 0;   /* 0x6ff94: dead */
    efx_req_ctor(req);
    FIELD(uint32_t, req, REQ_FLAGS) |= 1u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = pos[i];
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    eff = unitEfxPost(self, FIELD(void *, self, PEL_U_OBJ), 2, id, req, FIELD(void *, self, PEL_SE_OBJ));
    efx_req_dtor(req);
    return eff;
}

/* an effect that rides the shell: Stygian's sz_efx_on */
static void *efx_on(void *self, uint32_t id, void *unit)
{
    typedef void *(*attach_t)(void *);
    uint32_t buf[REQ_SIZE / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u), *eff;
    if (!self || !unit) return 0;
    efx_req_ctor(req);
    FIELD(void *, req, REQ_TARGET) = ((attach_t)((*(uint32_t **)unit)[VT_ATTACH / 4]))(unit);
    FIELD(uint32_t, req, REQ_FLAGS) |= 3u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = FIELD(float, unit, 0x40 + 4 * i);
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    FIELD(void *, req, 0x4) = unit;
    FIELD(uint8_t, req, 0xc) = FIELD(uint8_t, unit, SH_AREA);
    eff = efx_post_u(self, 2, id, req);
    efx_req_dtor(req);
    return eff;
}

/* ---- the crystal's mining point (0.5.6; tools/gather_em004_01.py). 4U (C): uShell032's init 0xc7f2c0 calls 0x9357ec(owner, record
 * 0x102e5a4, &pos, area, 0): a gathering point {radius 150, height 200, type 29, 1 gather, list 1} with the items of
 * [0x1002a5c + 4 * (u16 0x1003ed4[39] + 4 + rank)], kept as s16 +0x26c; record 0x102e5b4 (list 2: eggs) when the owner's W+0x797e is 1
 * (G: not ported). GU (C, monsters/dalamadur/module/dala_gather.c): the carve / gather point manager, type 2 (mining; 4U's 29 acts as
 * 2, S), icon 0, items from this entry's GPTS by the quest's GU rank (2 High, 4 G; none: no point, as 4U). A point that has been
 * mined frees itself; the crystal frees it when it ends. Per machine, nothing synced (as 4U). */
#define CPT_MGR     (*(uint8_t **)MAIN(0x1889ec0))
#define CPT_ARRAY   0x24
#define PT_POS      0x04
#define PT_LIFE     0x40
#define PT_RADIUS   0x44
#define PT_HEIGHT   0x48
#define PT_HANDLE   0x4c
#define PT_MAX      0x4e
#define PT_SURE     0x50
#define PT_FLAGS2   0x56
#define PT_TYPE     0x64
#define CRYSTAL_PT_RADIUS 150.0f
#define CRYSTAL_PT_HEIGHT 200.0f
#define CRYSTAL_PT_GATHERS 1u
#define CRYSTAL_PT_TYPE   2u    /* GU mining */
#define CRYSTAL_PT_LIST   1u
typedef uint8_t *(*pt_alloc_t)(void *mgr, uint32_t kind);
#define ptAlloc     FN(pt_alloc_t, 0x31b6e0)
typedef void (*pt_set_t)(void *pt, uint32_t v);
#define ptArea      FN(pt_set_t, 0x3191a0)
#define ptIcon      FN(pt_set_t, 0x3191d8)
typedef void (*pt_items_t)(void *pt, const void *table, uint32_t roll_now);
#define ptItems     FN(pt_items_t, 0x319358)
typedef void (*pt_reg_t)(void *mgr, void *pt, uint32_t zero);
#define ptRegister  FN(pt_reg_t, 0x31abac)
typedef uint8_t *(*pt_find_t)(void *mgr, int32_t h);
#define ptFind      FN(pt_find_t, 0x31b16c)
typedef void (*pt_free_t)(void *mgr, void *pt);
#define ptFree      FN(pt_free_t, 0x31aaf4)
#define QUEST_RUN   (*(uint8_t **)MAIN(0x188ad90))


static int gu_quest_rank(void)
{
    uint8_t *q = QUEST_RUN;
    const uint8_t *info = q ? FIELD(const uint8_t *, q, 0xa4) : 0;
    return info ? (int8_t)info[44] : -1;
}

static int32_t crystal_point_new(void *owner, const float *pos, uint32_t area)
{
    uint32_t size = 0, n;
    int rank = gu_quest_rank();
    const uint8_t *s = port_section(RUBY_BASARIOS_PORT, "GPTS", 0, &size), *items = 0;
    uint8_t *mgr = CPT_MGR, *p = 0;
    n = s && size >= 4 ? PORT_U32(s, 0) : 0;
    for (uint32_t i = 0; i < n && 4 + 8 * (i + 1) <= size && !items; i++) {
        const uint8_t *e = s + 4 + 8 * i;
        if ((int)e[0] == rank && e[1] == CRYSTAL_PT_LIST && PORT_U32(e, 4) + 4 <= size) items = s + PORT_U32(e, 4);
    }
    if (items && mgr && owner && pos) p = ptAlloc(mgr, 0);
    if (!p) {
        if (em004_01_line_ok()) logf("rbport: crystal mining point: none (rank %d, list %s, manager %x)", rank, items ? "found" : "missing", (uint32_t)mgr);
        return -1;
    }
    ptArea(p, area);
    for (int i = 0; i < 3; i++) FIELD(float, p, PT_POS + 4 * i) = pos[i];
    ptIcon(p, 0);
    FIELD(float, p, PT_RADIUS) = CRYSTAL_PT_RADIUS;
    FIELD(float, p, PT_HEIGHT) = CRYSTAL_PT_HEIGHT;
    FIELD(uint32_t, p, PT_TYPE) = CRYSTAL_PT_TYPE;
    p[PT_FLAGS2] |= 1;
    FIELD(uint16_t, p, PT_MAX) = CRYSTAL_PT_GATHERS;
    FIELD(uint16_t, p, PT_SURE) = CRYSTAL_PT_GATHERS;
    ptItems(p, items, 0);
    FIELD(float, p, PT_LIFE) = 0.0f;
    int32_t h = FIELD(int16_t, p, PT_HANDLE);
    ptRegister(mgr, p, 0);
    if (em004_01_line_ok()) logf("rbport: crystal mining point %d at %d %d %d area %u, rank %d (first item %u)", h, (int32_t)pos[0], (int32_t)pos[1],
                        (int32_t)pos[2], area, rank, FIELD(uint16_t, items, 2));
    return h;
}

static void crystal_point_free(void *self, const char *why)
{
    uint8_t *mgr = CPT_MGR, *p;
    int32_t h;
    if (!IS_CRYSTAL(FIELD(uint8_t, self, J_KIND))) return;
    h = FIELD(int32_t, self, J_POINT);
    FIELD(int32_t, self, J_POINT) = -1;
    if (h == -1) return;
    p = mgr && FIELD(void *, mgr, CPT_ARRAY) ? ptFind(mgr, h) : 0;
    if (p) ptFree(mgr, p);
    if (em004_01_line_ok()) logf("rbport: crystal mining point %d %s (%s)", h, p ? "freed" : "already mined", why);
}

/* ---- the class */
static struct {
    MtDTI dti;
    uint32_t dti_vt[2 + 3];
    uint32_t vt[2 + VT_SLOTS];
    uint8_t registered;
} s_cls;
static uint32_t s_serial, s_lines;

int em004_01_line_ok(void)
{
    if (s_lines >= J_LINES) return 0;
    s_lines++;
    return 1;
}

static void *alloc_dti(MtDTI *dti, uint32_t size)
{
    void *a = get_allocator(dti);
    void *(*alloc)(void *, uint32_t, uint32_t, uint32_t) = (*(void ***)a)[0x20 / 4];
    return alloc(a, size, 16, dti->w[7]);
}

static void *shot_new(MtDTI *dti)
{
    (void)dti;
    void *mem = alloc_dti(&s_cls.dti, J_SIZE);
    if (!mem) return 0;
    uShellEnemy_ctor(mem);
    FIELD(uint32_t, mem, 0) = (uint32_t)&s_cls.vt[2];
    for (uint32_t o = SIZE_uShellEnemy; o < J_SIZE; o++) FIELD(uint8_t, mem, o) = 0;
    FIELD(int32_t, mem, J_POINT) = -1;
    return mem;
}

static MtDTI *shot_dti(void *self) { (void)self; return &s_cls.dti; }

static void crystal_point_free(void *self, const char *why);

static void shot_delete(void *self)
{
    crystal_point_free(self, "crystal deleted");
    void *h = FIELD(void *, self, J_EFX);
    efx_finish(h);
    FIELD(void *, self, J_EFX) = 0;
    uShellEnemy_dtor(self);
    void *a = get_allocator(&s_cls.dti);
    ((void (*)(void *, void *))(*(void ***)a)[0x34 / 4])(a, self);
}

/* slot 16 = 4U slot 24 (base kill) */
static void shot_kill(void *self)
{
    crystal_point_free(self, "crystal ended");
    void *h = FIELD(void *, self, J_EFX);
    uShell_kill(self);
    efx_finish(h);
    FIELD(void *, self, J_EFX) = 0;
}

static void shot_end(void *self, const char *why)
{
    if (em004_01_line_ok())
        logf("rbport: shot %u (kind %u) end: %s", FIELD(uint32_t, self, J_SERIAL), FIELD(uint8_t, self, J_KIND), why);
    VCALL0(self, SLOT_KILL);
}

static int timer_out(void *self, float *t)                  /* 4U 0x9aad4c */
{
    if (*t > 0.0f) {
        *t -= FIELD(float, self, SH_DT);
        if (*t > 0.0f) return 0;
    }
    *t = 0.0f;
    return 1;
}

static void shot_angles(void *self)                         /* 4U 0xc61eb0: yaw +0x114, pitch +0x110 */
{
    const float *vel = V(self, J_VEL);
    FIELD(uint32_t, self, SH_ANGLES) = atan_u16(-vel[1], em004_01_vsqrt(vel[0] * vel[0] + vel[2] * vel[2]));
    FIELD(uint32_t, self, SH_ANGLES + 4) = atan_u16(vel[0], vel[2]);
}

void *em004_01_post_shell(void *owner, uint32_t kind, const float *pos, const float *vel, const float *acc, uint32_t group);

/* 4U 0x312484(mgr, id, owner, pos, area, -2) -> GU 0x4efb98 (Dalamadur's dala_snd_pos). The id names a request of the
 * monster's own SRQR: GU em004_00's requests 210 / 211 equal 4U em038's in their bank words (key 0x0a / 0x01 of group 0,
 * same flags and group words; C, scratch compare of both files), so Capcom kept the numbers and they play as they are. */
static uint32_t snd_pos(void *owner, uint32_t id, const float *pos, uint32_t area)
{
    void *m = SND_MGR;
    if (!m || !owner || !pos) return 0;
    snd_req_pos(m, id, owner, pos, area & 0xff, -2);
    return 1;
}

/* 4U 0xc62588 (effect of the kind's row 0x10278d8 + sound 211 at the point, every mode) + 0xc62918 modes 0 / 1 (the blast, subtype 90 for
 * kinds 14 / 33 / 50: tables 0x10287f0 / 0x10286dc, C) + for kind 50 on the ground (mode 1) uShell032 subtype 1 at the point (0xc6246c ->
 * 0x662544 -> 0x660e88 class 32, C) */
static void impact(void *self, void *owner, const float *pos, int blast, int ground)
{
    static const float zero[3] = {0.0f, 0.0f, 0.0f};
    uint32_t kind = FIELD(uint8_t, self, J_KIND);
    uint32_t snd = kind == KIND_MARKED ? SND_IMPACT16 : SND_IMPACT;
    void *h = em004_01_efx_world(owner, kind == KIND_VOLLEY ? FX_IMPACT33 : kind == KIND_LAST ? FX_IMPACT50 : kind == KIND_MARKED ? FX_IMPACT16 :
                        FX_IMPACT, pos);
    uint32_t s = snd_pos(owner, snd, pos, FIELD(uint8_t, self, SH_AREA));          /* 0xc627cc: area +0x130, owner +0x134 */
    if (em004_01_line_ok())
        logf("rbport: shot %u (kind %u) impact at %d %d %d: efx %x, sound %u %s, blast %u", FIELD(uint32_t, self, J_SERIAL), kind, (int32_t)pos[0],
             (int32_t)pos[1], (int32_t)pos[2], (uint32_t)h, snd, s ? "posted" : "no manager", (uint32_t)blast);
    if (blast) em004_01_post_shell(owner, KIND_BLAST, pos, zero, zero, FIELD(uint16_t, self, J_GROUP));
    if ((kind == KIND_LAST || kind == KIND_MARKED) && ground) {    /* 0xc6246c subtype 1 / 0xc6245c subtype 0, ground (mode 1) only */
        uint32_t sub = kind == KIND_LAST ? 1u : 0u;
        void *c = em004_01_post_shell(owner, sub ? KIND_CRYSTAL : KIND_CRYSTAL0, pos, zero, zero, GROUP_NEW);
        if (em004_01_line_ok()) logf("rbport: crystal (uShell032 subtype %u) at %d %d %d: %s", sub, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2],
                            c ? "posted" : "not posted");
    }
}

/* slot 9 = 4U slot 23 0xc61b80, subtype 14 */
static void shot_move(void *self)
{
    void *owner;
    float *pos = V(self, SH_POS), *prev = V(self, SH_POS2), *vel = V(self, J_VEL), *acc = V(self, J_ACC), dt;
    uShell_move(self);
    if ((FIELD(uint32_t, self, SH_STATE) & 7) - 1 >= 2) return;
    owner = FIELD(void *, FIELD(uint8_t *, self, SH_PARAM), 0xc);
    dt = FIELD(float, self, SH_DT);
    if (FIELD(uint8_t, self, J_KIND) == KIND_BLAST) {
        uint32_t act = FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE);
        FIELD(float, self, J_AGE) += dt;
        if (act) FIELD(uint8_t, self, J_SAW) = 1;
        if (FIELD(float, self, J_AGE) <= dt && em004_01_line_ok())                /* its first frame only (0.5.6: was 3 frames, it used up the budget) */
            logf("rbport: blast %u frame: active byte %u, hit byte %u", FIELD(uint32_t, self, J_SERIAL), act, FIELD(uint8_t, self, SH_ATK0 + ATK_HIT));
        if (FIELD(float, self, J_AGE) >= BLAST_LIFE) shot_end(self, "200 frames");
        else if (FIELD(uint8_t, self, J_SAW) && !act) shot_end(self, "attack over");
        return;
    }
    if (IS_CRYSTAL(FIELD(uint8_t, self, J_KIND))) {         /* uShell032 slot 23 0xc7f46c: wait out +316, then slot 25 0xc7f4bc */
        uint8_t *orec = owner ? FIELD(uint8_t *, owner, EN_RECORD) : 0;
        if (!orec || FIELD(int32_t, orec, REC_HP) <= 0) {   /* port guard: its effects post through the owner (4U: its sound object) */
            shot_end(self, "owner down");
            return;
        }
        if (timer_out(self, V(self, J_LIFE))) {
            int sub1 = FIELD(uint8_t, self, J_KIND) == KIND_CRYSTAL;
            void *h = em004_01_efx_world(owner, sub1 ? FX_SHATTER : FX_SHATTER0, pos);
            if (em004_01_line_ok()) logf("rbport: crystal %u shatters (%s) at %d %d %d: efx %x", FIELD(uint32_t, self, J_SERIAL),
                                sub1 ? "em039_204" : "em039_004", (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (uint32_t)h);
            shot_end(self, "600 frames");
        }
        return;
    }
    if (timer_out(self, V(self, J_LIFE))) {
        impact(self, owner, pos, 1, 0);
        shot_end(self, "life out");
        return;
    }
    if (FIELD(uint8_t, self, SH_ATK0 + ATK_HIT) != 255) {
        impact(self, owner, pos, 0, 0);
        shot_end(self, "hit a hunter");
        return;
    }
    copy3(prev, pos);
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;
    for (int i = 0; i < 3; i++) {                           /* 0x9ab0a0: position += v dt + a dt^2 / 2, then v += a dt */
        pos[i] += vel[i] * dt + acc[i] * dt * dt * 0.5f;
        vel[i] += acc[i] * dt;
    }
    shot_angles(self);
    {
        float out[4] = {0, 0, 0, 0};
        void *col = COL_MGR;
        if (col && mapSegment(col, pos, prev, FIELD(uint8_t, self, SH_AREA), out, 0, 16, colFlags(self) | 0x80u)) {
            copy3(pos, out);
            impact(self, owner, pos, 1, 1);                 /* 0xc61f8c: mode 1 */
            shot_end(self, "ground");
        }
    }
}

/* slot 79: base set-up, then 4U init 0xc61058 / 0xc618f8 (shot) / 0xc544d0 (blast) */
static int shot_setup(void *self, void *param)
{
    typedef void (*arm_t)(void *, uint32_t, int32_t, int32_t, uint32_t, uint32_t, uint32_t, float);
    void *owner;
    float *pos = V(self, SH_POS);
    uint32_t kind = FIELD(uint8_t, self, J_KIND), group = FIELD(uint16_t, self, J_GROUP);
    if (uShellEnemy_setup(self, param) != 1) return 0;
    owner = FIELD(void *, param, 0xc);
    copy3(pos, V(self, J_POS));
    copy3(V(self, SH_POS2), pos);
    if (IS_ROCK(kind)) {                                    /* kinds 14 / 33 / 50: flight em039_006 (rows 0x1027488), life 100, record 13 */
        shot_angles(self);
        FIELD(void *, self, J_EFX) = efx_on(owner, FX_FLIGHT, self);
        FIELD(float, self, J_LIFE) = J_LIFE0;
    } else if (IS_CRYSTAL(kind)) {                          /* uShell032 init 0xc7f2c0: em039_003 on it (x 1.2 / 1.0 / 1.2 for subtype 1 only) */
        FIELD(void *, self, J_EFX) = efx_on(owner, kind == KIND_CRYSTAL ? FX_CRYSTAL : FX_CRYSTAL0, self);
        FIELD(float, self, J_LIFE) = CRYSTAL_LIFE;
        FIELD(int32_t, self, J_POINT) = crystal_point_new(owner, pos, FIELD(uint8_t, self, SH_AREA));
    }
    if (!IS_CRYSTAL(kind) && uShell_hasHitData(self) == 1) {
        ((arm_t)((*(uint32_t **)self)[SLOT_ARM]))(self, 0, (int32_t)(IS_ROCK(kind) ? HDS_SHOT : HDS_BLAST), -1, 31, 2,
                                                  IS_ROCK(kind) ? GROUP_NEW : group, FIELD(float, self, SH_ATK0 + ATK_F14));
        FIELD(uint16_t, self, J_GROUP) = FIELD(uint16_t, self, SH_ATK0 + ATK_GROUP);
        FIELD(uint8_t, self, J_ARMED) = 1;
    }
    if (em004_01_line_ok())
        logf("rbport: shot %u kind %u at %d %d %d vel %d %d %d (x100) armed %u group %u efx %x", FIELD(uint32_t, self, J_SERIAL), kind,
             (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (int32_t)(V(self, J_VEL)[0] * 100.0f), (int32_t)(V(self, J_VEL)[1] * 100.0f),
             (int32_t)(V(self, J_VEL)[2] * 100.0f), FIELD(uint8_t, self, J_ARMED), FIELD(uint16_t, self, J_GROUP), (uint32_t)FIELD(void *, self, J_EFX));
    return 1;
}

static void shot_register(void)
{
    const uint32_t *bv = (const uint32_t *)VT_uShellEnemy, *bd = (const uint32_t *)DTIVT_uShellEnemy;
    for (int i = 0; i < 2 + VT_SLOTS; i++) s_cls.vt[i] = bv[i - 2];
    s_cls.vt[2 + SLOT_DEL] = (uint32_t)shot_delete;
    s_cls.vt[2 + SLOT_DTI] = (uint32_t)shot_dti;
    s_cls.vt[2 + SLOT_MOVE] = (uint32_t)shot_move;
    s_cls.vt[2 + SLOT_SETUP] = (uint32_t)shot_setup;
    s_cls.vt[2 + SLOT_KILL] = (uint32_t)shot_kill;
    for (int i = 0; i < 2 + 3; i++) s_cls.dti_vt[i] = bd[i - 2];
    s_cls.dti_vt[2 + 2] = (uint32_t)shot_new;
    MtDTI_ctor(&s_cls.dti, "uShellEm004RubyShot", DTI_uShellEnemy, J_SIZE, 0, 0, 0);
    s_cls.dti.w[0] = (uint32_t)&s_cls.dti_vt[2];
    s_cls.registered = 1;
}

/* 4U 0x661f6c + ctor 0xc636d8: GU's request tail as Tidal's jet_post */
void *em004_01_post_shell(void *owner, uint32_t kind, const float *pos, const float *vel, const float *acc, uint32_t group)
{
    uint8_t *mgr = SHELL_MGR, *param;
    void *shell;
    uint32_t live = 0, row = SHELL_ROW;
    if (!mgr) return 0;
    for (int i = 0; i < SHELL_MAX_LIVE; i++) {
        uint8_t *u = FIELD(uint8_t *, mgr, SHELL_LIVE_LIST + 4 * i);
        if (u && (FIELD(uint32_t, u, SH_STATE) & 7) - 1 < 2) live++;
    }
    if (live >= SHELL_MAX_LIVE) return 0;
    if (!s_cls.registered) shot_register();
    if (FIELD(uint32_t, owner, OWNER_SLOT_01) != row && em004_01_line_ok())
        logf("rbport: owner shell01 slot is %u, not %u: using %u", FIELD(uint32_t, owner, OWNER_SLOT_01), row, row);
    param = alloc_dti(DTI_PARAM, 64);
    if (!param) return 0;
    for (int i = 0; i < 64; i += 4) FIELD(uint32_t, param, i) = 0;
    FIELD(uint32_t, param, 0) = VT_PARAM;
    FIELD(uint32_t, param, 4) = row;
    FIELD(uint32_t, param, 8) = 0;
    FIELD(void *, param, 0xc) = owner;
    for (int i = 0; i < 3; i++) FIELD(float, param, 0x10 + 4 * i) = pos[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, param, 0x30 + 4 * i) = FIELD(uint32_t, owner, SH_ANGLES + 4 * i);
    FIELD(uint16_t, param, 0x3c) = 0xffff;
    shell = shot_new(&s_cls.dti);
    if (!shell) {
        ((void (*)(void *))((*(uint32_t **)param)[1]))(param);
        return 0;
    }
    FIELD(uint8_t, shell, J_KIND) = (uint8_t)kind;
    FIELD(uint16_t, shell, J_GROUP) = (uint16_t)group;
    copy3(V(shell, J_POS), pos);
    copy3(V(shell, J_VEL), vel);
    copy3(V(shell, J_ACC), acc);
    FIELD(uint32_t, shell, J_SERIAL) = ++s_serial;
    uShell_setResource(shell, fileResource(0, SHELL_FILE));
    if (((shell_setup_t)((*(uint32_t **)shell)[SLOT_SETUP]))(shell, param) != 1) {
        if (em004_01_line_ok()) logf("rbport: shot set-up failed (kind %u)", kind);
        VCALL0(shell, SLOT_DEL);
        return 0;
    }
    unitAdd(UNIT_MGR, 18, shell, 0, 0);
    shellMgrAdd(SHELL_MGR, shell);
    return shell;
}

/* shell init 0xc61ad0..0xc61b18: record {2, joint 2, 210} (0x1027b00 rows 14 / 33 / 50) -> 0x304c34(mgr, 210, owner, joint 2, area, -2) = a
 * one-shot request at the OWNER's joint 2 (0xb054ac; owner position if absent) through 0x312100: not on the shell, not followed */
void em004_01_snd_pos_joint(void *self)
{
    float jp[4] = {0, 0, 0, 0};
    uint32_t s;
    jointPos(self, SND_JOINT, jp);
    s = snd_pos(self, SND_FLIGHT, jp, FIELD(uint8_t, self, EN_AREA));
    if (em004_01_line_ok()) logf("rbport: shot sound %u at joint %u: %s", SND_FLIGHT, SND_JOINT, s ? "posted" : "no manager");
}

/* the launcher 0x806c94(this, 14, table, i, {4096, 140}) */
static void launch(void *self, uint32_t row_yaw)
{
    float pos[4] = {0, 0, 0, 0}, vel[3] = {0.0f, 12.6f, 20.0f}, acc[3] = {0.0f, -0.8f, 0.0f};
    jointPos(self, EN_JOINT, pos);
    em004_01_rot_y(vel, 4096u * (1u + row_yaw));                     /* the launcher's turn */
    em004_01_rot_y(vel, FIELD(uint32_t, self, SH_ANGLES + 4));       /* the shell init's turn by the owner's yaw (owner +0x114) */
    if (em004_01_post_shell(self, KIND_SHOT, pos, vel, acc, GROUP_NEW)) em004_01_snd_pos_joint(self);
}

/* GU 0xd28bc8 (r4 = this): d28aa8 step 1, every frame the motion has not ended. 4U 0x802280..0x8022e8 */
int em004_01_shot_c(uint32_t *regs)
{
    static void *s_self;
    static uint32_t s_act;
    static uint8_t s_done;
    void *self = (void *)regs[R4];
    uint32_t act;
    if (!self || FIELD(uint16_t, self, EN_ID) != RUBY_BASARIOS_EM_ID) return 0;
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7 || FIELD(uint8_t, self, EN_ACT_NUM) != 81) return 0;
    act = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (s_self != self || s_act != act) {
        s_self = self;
        s_act = act;
        s_done = 0;
    }
    if (s_done || !atFrame(self, FRAME_FIRE)) return 0;
    s_done = 1;
    if (em004_01_line_ok()) logf("rbport: 7/81 frame 50: two rock shots (motion %x, owner shell slot %u)", curMotion(self), FIELD(uint32_t, self, OWNER_SLOT_01));
    launch(self, 13);
    launch(self, 14);
    return 0;
}
