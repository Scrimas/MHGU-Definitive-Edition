/* se4u.c: 4U sounds GU has no request for (se4u.h). C = read in code, S = strong, G = guess.
 *
 * The sounds: tools/se4u.py (4U's quest-bank requests 239 / 424..426 / 430..432 and jingle-bank requests 19 / 20 with
 * their waves as our own GU request + two banks, loose files romfs/nativeNX/mhgu_de/se4u*, shipped in core).
 * GU (C): a sound request is a 36-byte entry in the sound manager's queue (manager *0x1896f5c, 64 entries from +236)
 * holding the rSoundRequest resource itself (+0x20, one reference taken: 0x887648); GU's request functions take it
 * from a unit's sound component slot (unit +0x111c, 14 slots from +0x170: 0x4d5e14), so ours fill the entry the same
 * way with our resource: 0x4efb98 (a point, kind 8; 4U 0x312484's pair, W) and 0x4efb04 (2D, kind 0), with 0x4df890
 * (4U 0x2fa04c's pair, W) as 0x4efb98's area test. The resource: sResource vt[0x30](mgr, rSoundRequest DTI, path, 1),
 * the call GU's own request loader 0xb67a0c makes for each bank of a request (bank paths -> +0x58), so the bank and
 * its waves come with it (S: loaded at once, as that loader stores the bank right away), kept for good.
 * 4U (C): 0x2fff1c puts the sound on the unit's joint (0x31218c, type 3), area-gated; here a point at that joint when
 * requested (shell.c's way for 4U 0x312100). 0x2faea8 (431) is 2D, no area test, as GU's 0x4efb04. 0x2fce0c (425,
 * the Wystone loop) attaches it to the player (kind 7, area-gated): here a point at the player's joint 0.
 * Kinds of a queue entry (+2): 0 2D, 8 point, 1 jingle: GU 0x4eec94 queues the request at the manager's +0xc4 as
 * kind 1 (C), S the pair of 4U 0xbe26c4 (the jingle bank +0x90, kind 1, C); ours queue our jingle requests the
 * same way.
 * The frenzy start sting 4U 0x2fd110 (se4u_sting, C): only when a hunter is in the monster's area (0x2fa04c) and
 * the manager's byte +0x10744 is 2 (not ported: its meaning not traced, G a play state); frenzy: SE 231 of the quest
 * bank 2D (0x312098 kind 0) + jingle 19, then W+0x790e = 1; Apex: jingle 20, then W+0x7af2 = 1 (the W bytes are the
 * caller's). GU's quest request 231 is the same sound (ef_virus01, group 2 note 0xe in both), so 231 plays GU's own
 * quest request: the sound manager's +0xd8 (0x4ee39c returns it for the quest bank kind, S that it is the manager
 * *0x1896f5c, the function sits with 0x4efb04). */
#include "game.h"
#include "util.h"
#include "se4u.h"

#define RES_MGR       0x2126a64     /* sResource (behind GOT 0x1839450) */
#define DTI_RSNDREQ   0x2125bec     /* rSoundRequest (GOT 0x183962c; its DTI ctor at 0xb683bc names it) */
#define SE4U_PATH     "mhgu_de\\se4u"   /* tools/se4u.py PATH */
#define SND_MGR       (*(uint8_t **)MAIN(0x1896f5c))
#define SND_QUEUE     236
#define SND_QUEUE_N   64
#define SND_ENTRY     36
#define SND_QUEST_REQ 0xd8          /* GU's quest request snd_com_qst (0x4ee39c) */
#define UNIT_AREA     0x1054        /* u8 map area of a unit [4U W+0x14c, the area 0x2fff1c's callers pass] */
#define K_2D          0
#define K_JINGLE      1
#define K_POINT       8

typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);
#define sndAreaOk     FN(int (*)(void *, uint32_t), 0x4df890)
#define resAddRef     FN(void (*)(void *), 0x887648)

/* per request: 4U joint (0x937c10 / 0x937990: 1, 0x7082a0: 2, the player's sounds: 0) and how it plays: at the unit's
 * joint (2D without a unit), 2D, as a jingle; gu = GU's own quest request instead of ours */
enum { M_POINT, M_2D, M_JINGLE };
static const struct { uint16_t se; uint8_t joint, mode, gu; } s_se[] = {
    { 239, 1, M_POINT, 0 }, { 424, 0, M_POINT, 0 }, { 425, 0, M_POINT, 0 }, { 426, 0, M_POINT, 0 },
    { 430, 1, M_POINT, 0 }, { 431, 0, M_POINT, 0 }, { 432, 2, M_POINT, 0 },
    { 19, 0, M_JINGLE, 0 }, { 20, 0, M_JINGLE, 0 }, { 231, 0, M_2D, 1 },
    { 208, 0, M_POINT, 0 },     /* GU Gore's virus area hum, our copy (tools/se4u.py GU_SE): frenzy.c PATCH_SE */
};
#define N_SE ((int)(sizeof s_se / sizeof s_se[0]))

static void *s_req;
static uint8_t s_tried;

static void *request(void)
{
    if (!s_tried) {
        s_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = (*(res_get_t **)mgr)[0x30 / 4];
        s_req = get(mgr, (void *)MAIN(DTI_RSNDREQ), SE4U_PATH, 1);
        logf("se4u: request %s -> %x", SE4U_PATH, (uint32_t)(uintptr_t)s_req);
    }
    return s_req;
}

/* a free queue entry (0x4efb98's scan), 0 when all 64 are taken */
static uint8_t *queue_slot(uint8_t *m)
{
    for (int i = 0; i < SND_QUEUE_N; i++) {
        uint8_t *e = m + SND_QUEUE + SND_ENTRY * i;
        if (!e[0]) return e;
    }
    return 0;
}

/* pos: the point of an M_POINT sound (0 = the unit's joint), area: the map area a hunter must be in, quiet: no log
 * line when it plays */
static void play(void *unit, uint32_t se, const float *pos, uint32_t area, int quiet)
{
    int k = 0;
    while (k < N_SE && s_se[k].se != se) k++;
    uint8_t *m = SND_MGR;
    void *req = k == N_SE || !m ? 0 : s_se[k].gu ? FIELD(void *, m, SND_QUEST_REQ) : request();
    if (k == N_SE || !m || !req) {
        logf("se4u: SE %u not played (%s)", se, k == N_SE ? "not ours" : !m ? "no sound manager" : "no request");
        return;
    }
    if (unit && sndAreaOk(m, area) != 1) return;       /* no hunter in its area: 4U and GU drop it too */
    uint8_t *e = queue_slot(m);
    if (!e) {
        logf("se4u: SE %u not played (queue full)", se);
        return;
    }
    e[0] = 1;
    e[1] = 0;
    FIELD(uint32_t, e, 0x10) = se;
    if (unit && s_se[k].mode == M_POINT) {             /* 0x4efb98 */
        float p[4];
        if (pos) p[0] = pos[0], p[1] = pos[1], p[2] = pos[2];
        else jointPos(unit, s_se[k].joint, p);
        e[2] = K_POINT;
        e[3] = 1;
        FIELD(float, e, 4) = p[0];
        FIELD(float, e, 8) = p[1];
        FIELD(float, e, 0xc) = p[2];
        FIELD(void *, e, 0x14) = unit;
        FIELD(void *, e, 0x1c) = unit;
    } else {                                           /* 0x4efb04 / 0x4eec94 */
        e[2] = s_se[k].mode == M_JINGLE ? K_JINGLE : K_2D;
        e[3] = 0;
        FIELD(uint32_t, e, 0x1c) = 0;
    }
    FIELD(void *, e, 0x20) = req;
    resAddRef(req);
    if (!quiet) logf("se4u: SE %u %s %x area %u", se, e[2] == K_POINT ? "at unit" : e[2] == K_JINGLE ? "jingle" : "2D",
         (uint32_t)(uintptr_t)unit, area);
}

void se4u_play(void *unit, uint32_t se)
{
    play(unit, se, 0, unit ? FIELD(uint8_t, unit, UNIT_AREA) : 0, 0);
}

void se4u_play_at(void *unit, uint32_t se, const float *pos, uint32_t area, int quiet)
{
    play(unit, se, pos, area, quiet);
}

void se4u_sting(void *monster, int apex)
{
    if (!monster) return;
    if (!apex) se4u_play(monster, 231);
    se4u_play(monster, apex ? 20 : 19);
}
