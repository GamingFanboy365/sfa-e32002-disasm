/* Code that rebuild_2001.py adds to the shipped main.dol. Freestanding C, linked at 0x803E4000.
 * It draws the level select, the status display and the message window of the May 2001 build, and
 * starts the missions. Pictures, texts and settings stand in the asset block that the script writes.
 *
 * clang --target=powerpc-unknown-eabi -mcpu=750 -Os -ffreestanding -fno-builtin -fno-pic \
 *       -fno-zero-initialized-in-bss -fno-jump-tables -c payload_2001.c -o payload.o
 * ld.lld -T payload_2001.ld payload.o -o payload.elf && llvm-objcopy -O binary payload.elf payload.bin */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;
typedef unsigned int u32; typedef int s32; typedef float f32;
#define ASSETS ((Assets *)0x803EA000)
#define G(type, address) (*(volatile type *)(address))
#define FN(address, ret, ...) ((ret(*)(__VA_ARGS__))(address))

typedef struct { s16 tex, u, w, adv; } Glyph;
typedef struct { s32 map, point, player; const char *name, *brief; s16 face, frames; const u16 *bits; } Mission;
typedef struct {
    u32 magic, options, missions, nmission;
    const char *str[16];
    Glyph glyph[128];
    Mission mission[5];
    void *tex[96];
    const char *help[112];  /* name and description of every item, by the number that the item lists of 2002 still have */
    const u16 *prison;  /* what Fox has when he wakes up in the prison */
} Assets;
enum { O_HUD = 1, O_LETTERBOX = 2, O_WINDOW = 8, O_MENU = 16, O_DEBUG = 32, O_EARLY = 64 };
enum { S_COPYRIGHT, S_PLAY, S_RETURN, S_QUIT, S_STATUS, S_SCARABS, S_PRESS, S_ACTIVE, S_PAUSED, S_MAGIC, S_ITEMS, S_TRICKY, S_CANCEL, S_ACTIONS };
/* numbers of the pictures, the same order as TEXTURES in the script */
enum { T_CHOOSE, T_ROTATE, T_CONFIRM, T_LOGO, T_HOLO, T_NOISE, T_WINGL, T_PLATEL, T_PLATER, T_WINGR, T_PLATEM,
       T_BIGTL, T_BIGTR, T_BIGBL, T_BIGBR, T_FACE0, T_FACE1, T_FACE2, T_A, T_B, T_SCARAB, T_BADGE, T_MASK,
       T_FOX, T_SNOW, T_TRICKY, T_PACK, T_STAFF, T_CSTICK,
       T_TFRAME, T_PFRAME, T_PIP, T_BAR, T_RIBBON, T_ACTIVE, T_ARROWH, T_ARROWV, T_KNOB, T_CELL, T_LHEAD, T_LFOOT, T_LMARK, T_MAP,
       T_STAR0, T_STAR4 = T_STAR0 + 4, T_LINE, T_LINEFULL, T_MAPHOLLOW, T_MAPFORT, T_MAPWASTES, T_TAIL, T_BOLT, T_DISTRACT, T_FONT };

#define mainGetBits FN(0x80021AD4, u32, u32)
#define mainSetBits FN(0x80021BEC, void, u32, u32)
#define padGetPressed FN(0x800147CC, u32, u32)
#define padDisableButtons FN(0x80014520, void, u32, u32)
#define objGetPlayer FN(0x8002D810, void *, void)
#define mainStartMap FN(0x80022154, void, s32, s32, s32, s32)
#define mapGetFolder FN(0x80049B14, s32, s32)
#define folderLoad FN(0x80046068, void, s32, u32)
#define timeStop FN(0x80021FF8, void, s32)
#define timeStopKeepsDisplay FN(0x80021FEC, void, s32)
#define sfxPlay FN(0x8000BB28, u32, void *, u32)

static struct { s32 ready, mission, paused, frames, shown, over, won, bars, status, first, thing, grown, named; s32 last[4]; u32 rnd; } st = { 0, -1, 0, 0, 0, 0, 0, 0, 0, 1, -1, 0, 0, { 0, 0, 0, 0 }, 12345 };

/* ---------------------------------------------------------------- drawing */
static void texInit(u8 *t) {
    FN(0x80258608, void, void *, void *, u16, u16, u32, u32, u32, u32)
    (t + 0x20, t + 0x60, *(u16 *)(t + 10), *(u16 *)(t + 12), t[0x16], t[0x17], t[0x18], 0);
    FN(0x8025887C, void, void *, u32, u32, u32, u32, u32, f32, f32, f32)(t + 0x20, 1, 1, 0, 0, 0, 0.f, 0.f, 0.f);
    FN(0x80258A10, void, void *, void *)(t + 0x20, t);
    *(u32 *)(t + 0x40) = 0; t[0x48] = 0;
}
static void setup(void) {
    int i;
    if (st.ready) return;
    st.ready = 1;
    for (i = 0; i < 96; i++) if (ASSETS->tex[i]) texInit(ASSETS->tex[i]);
}

/* A rectangle in screen pixels with a part of a texture (u0 to v1 in texels), or in one colour. */
static __attribute__((noinline)) void quad(void *tex, f32 x, f32 y, f32 w, f32 h, f32 u0, f32 v0, f32 u1, f32 v1, u32 rgba, f32 skew) {
    volatile u8 *f8 = (u8 *)0xCC008000; volatile s16 *f16 = (s16 *)0xCC008000; volatile f32 *ff = (f32 *)0xCC008000;
    u32 colour = rgba; int i;
    f32 tw = 1, th = 1;
    FN(0x80255898, void, void)();
    FN(0x80254E28, void, u32, u32)(0, 1); FN(0x80254E28, void, u32, u32)(9, 1);
    if (tex) {
        FN(0x80254E28, void, u32, u32)(13, 1);
        tw = *(u16 *)((u8 *)tex + 10); th = *(u16 *)((u8 *)tex + 12);
    }
    FN(0x8025A128, void, u32, u32 *)(0, &colour);
    FN(0x8025A19C, void, u32, u32)(0, 0x0C); FN(0x8025A208, void, u32, u32)(0, 0x1C);
    FN(0x80259A98, void, u32)(0);
    if (tex) {
        FN(0x8025A440, void, u32, u32, u32, u32)(0, 0, 0, 0xFF);
        FN(0x80259DBC, void, u32, u32, u32, u32, u32)(0, 15, 8, 14, 15);
        FN(0x80259E3C, void, u32, u32, u32, u32, u32)(0, 7, 4, 6, 7);
    } else {
        FN(0x8025A440, void, u32, u32, u32, u32)(0, 0xFF, 0xFF, 0xFF);
        FN(0x80259DBC, void, u32, u32, u32, u32, u32)(0, 15, 15, 15, 14);
        FN(0x80259E3C, void, u32, u32, u32, u32, u32)(0, 7, 7, 7, 6);
    }
    FN(0x8025A274, void, u32, u32, u32)(0, 0, 0);
    FN(0x80259EC0, void, u32, u32, u32, u32, u32, u32)(0, 0, 0, 0, 1, 0);
    FN(0x80259F80, void, u32, u32, u32, u32, u32, u32)(0, 0, 0, 0, 1, 0);
    FN(0x80259A6C, void, u32)(0); FN(0x80258150, void, u32)(tex == 0);  /* a real GameCube needs a colour channel or a texture coordinate */
    FN(0x80256680, void, u32)(tex != 0); FN(0x8025A61C, void, u32)(1);
    if (tex) {
        FN(0x802563B0, void, u32, u32, u32, u32, u32, u32)(0, 1, 4, 0x3C, 0, 0x7D);
        FN(0x8004D848, void, void *, u32)(tex, 0);
    }
    FN(0x80256F9C, void, u32)(0);
    FN(0x8025B2C4, void, void *, u32)((void *)0x80381168, 1);
    FN(0x8025AA84, void, u32, u32, u32)(0, 7, 0);
    G(u8, 0x803C6B38) = 0; G(u32, 0x803C6B34) = 7; G(u8, 0x803C6B32) = 0; G(u8, 0x803C6B3A) = 1;
    FN(0x8025A900, void, u32, u32, u32, u32)(1, 4, 5, 5);
    FN(0x80256D28, void, u32, u32, u32)(0x80, 1, 4);
    for (i = 0; i < 4; i++) {
        int right = i == 1 || i == 2, low = i > 1;
        *f8 = 0x3C;
        *f16 = (s16)(4.f * (x + (right ? w : 0.f) + (low ? 0.f : skew)));
        *f16 = (s16)(4.f * (y + (low ? h : 0.f)));
        *f16 = -8;
        if (tex) { *ff = (right ? u1 : u0) / tw; *ff = (low ? v1 : v0) / th; }
    }
    FN(0x8000F404, void, void)();
}
static void *T(int n) { return ASSETS->tex[n]; }
static int tw(int n) { return T(n) ? *(u16 *)((u8 *)T(n) + 10) : 0; }
static int th(int n) { return T(n) ? *(u16 *)((u8 *)T(n) + 12) : 0; }
static __attribute__((noinline)) void pic(int n, f32 x, f32 y, f32 w, f32 h, int alpha) {
    if (T(n)) quad(T(n), x, y, w, h, 0, 0, tw(n), th(n), 0xFFFFFF00 | (alpha & 255), 0);
}
static __attribute__((noinline)) void pic1(int n, f32 x, f32 y, int alpha) { pic(n, x, y, tw(n), th(n), alpha); }
static __attribute__((noinline)) void box(f32 x, f32 y, f32 w, f32 h, u32 rgba) { quad(0, x, y, w, h, 0, 0, 0, 0, rgba, 0); }

static __attribute__((noinline)) f32 textWidth(const char *s, f32 size, int count) {
    f32 w = 0;
    for (; *s && *s != '\n' && count; s++, count--) w += ASSETS->glyph[*s & 127].adv * size;
    return w;
}
/* The slanted font of 2001: 16 texels high. count: letters to show, -1 = all. Returns the letters drawn. */
static __attribute__((noinline)) int text(const char *s, f32 x, f32 y, f32 size, u32 rgba, int count) {
    f32 left = x; int n = 0;
    for (; *s && n != count; s++, n++) {
        const Glyph *g = &ASSETS->glyph[*s & 127];
        if (*s == '\n') { x = left; y += 17.f * size; continue; }
        if (g->w && T(g->tex)) quad(T(g->tex), x, y, g->w * size, 16.f * size, g->u, 0, g->u + g->w, 16, rgba, 0);
        x += g->adv * size;
    }
    return n;
}
static __attribute__((noinline)) void textMid(const char *s, f32 x, f32 y, f32 size, u32 rgba) {
    text(s, x - textWidth(s, size, -1) * .5f, y, size, rgba, -1);
}
/* Lines in the middle of a window; count as in text(). */
static __attribute__((noinline)) void lines(const char *s, f32 x, f32 y, f32 size, f32 step, u32 rgba, int count) {
    while (*s && count) {
        const char *end = s;
        int n = 0;
        while (*end && *end != '\n') { end++; n++; }
        text(s, x - textWidth(s, size, -1) * .5f, y, size, rgba, count < 0 || count > n ? n : count);
        if (count > 0) count = count > n ? count - n : 0;
        y += step;
        s = *end ? end + 1 : end;
    }
}
static char *number(char *end, int v, int digits) {
    *end = 0;
    if (v < 0) v = 0;
    while (digits--) { *--end = '0' + v % 10; v /= 10; }
    return end;
}
static int rnd(int n) { st.rnd = st.rnd * 1103515245 + 12345; return (st.rnd >> 16) % n; }

static void plate(const char *name, f32 cx, f32 y, f32 w) {
    f32 x = cx - w * .5f;
    pic(T_PLATEM, x + 12, y, w - 24, 58, 255);
    pic1(T_PLATEL, x, y, 255); pic1(T_PLATER, x + w - 12, y, 255);
    pic1(T_WINGL, x - 48, y - 18, 255); pic1(T_WINGR, x + w - 4, y - 18, 255);
    textMid(name, cx, y + 21, 1.f, 0xFFFFFFFF);
}
/* The window with white and blue lines; the message window has a knob at every corner. */
static __attribute__((noinline)) void frame(f32 x, f32 y, f32 w, f32 h, int a) {
    box(x - 5, y - 5, w + 10, 5, 0x1860C000 | a); box(x - 5, y + h, w + 10, 5, 0x1860C000 | a);
    box(x - 5, y, 5, h, 0x1860C000 | a); box(x + w, y, 5, h, 0x1860C000 | a);
    box(x - 4, y - 4, w + 8, 3, 0xE8F4FF00 | a); box(x - 4, y + h + 1, w + 8, 3, 0xE8F4FF00 | a);
    box(x - 4, y - 1, 3, h + 2, 0xE8F4FF00 | a); box(x + w + 1, y - 1, 3, h + 2, 0xE8F4FF00 | a);
}
static __attribute__((noinline)) void window(f32 x, f32 y, f32 w, f32 h, int a) {
    int i;
    for (i = 0; i < 4; i++) box(x, y + h * i / 4, w, h / 4, (0x18508C00 + 0x00080C00 * (3 - i)) | (a * 190 / 255));
    frame(x, y, w, h, a);
    pic1(T_KNOB, x - 13, y - 13, a); pic1(T_KNOB, x + w - 9, y - 13, a);
    pic1(T_KNOB, x - 13, y + h - 9, a); pic1(T_KNOB, x + w - 9, y + h - 9, a);
}

/* ---------------------------------------------------------------- level select */
/* What a mission needs: number and value, up to FFFF. A game bit, with 0x8000 a group of objects of the map, with
 * 0x2000 an effect (sky, fog), which needs the player and comes later; with 0x4000, for tests, when Z is pressed. */
static void state(int map, const u16 *bits, int later) {
    void *player = objGetPlayer();
    if (bits) for (; bits[0] != 0xFFFF; bits += 2) {
        if ((bits[0] & 0x6000) != later) continue;
        if (bits[0] & 0x8000) FN(0x800E7374, void, s32, s32, s32)(map, bits[0] & 0xFF, bits[1]);
        else if (later == 0x2000) FN(0x80008798, void, void *, void *, u32, s32)(player, player, bits[0] & 0xFFF, 0);
        else mainSetBits(bits[0] & 0x1FFF, bits[1]);
    }
}
static void toMenu(void) {
    u32 bit;
    st.mission = -1; st.paused = 0; st.frames = 0;
    mainStartMap(41, 0, 1, -1);
    for (bit = 0xA63; bit <= 0xA67; bit++) mainSetBits(bit, 1);
}
/* From a mission back to the level select. Scenes such as the end of the boss reserve two folders for what comes next (DarkIce
 * Mines there); a reserved folder is not given up, and the map screen would read its movements from the files of the wrong one. */
static void leave(void) {
    FN(0x80045F28, int, int, int, int)(0, 0, 1);  /* give up both */
    FN(0x80045B60, void, void)();                 /* and go on loading, if a scene has stopped it */
    folderLoad(mapGetFolder(41), 0x10000000);
    toMenu();
}
/* in place of mainStartMap, when the front end starts. The files of the title must have been read before: the sun,
 * the moon and the marker above a target are made then, and their models are in no other folder. */
void hookBoot(void) { folderLoad(mapGetFolder(41), 0x10000000); toMenu(); }

/* in place of mapWarp in the world map */
void hookStart(void) {
    int n = G(s8, 0x803C72CA);
    const Mission *m;
    if (n < 0 || n >= (int)ASSETS->missions) n = 0;
    m = &ASSETS->mission[n];
    st.mission = n; st.over = 0; st.won = 0; st.frames = 0; st.shown = 300; st.first = 1; st.named = 0;
    mainStartMap(m->map, m->point, m->player, -1);
    state(m->map, m->bits, 0);
}

/* in place of every mapWarp. The ways out of a mission lead to the level select: place 0x12 is the title, where the game
 * goes after a death, and the boss has no other places than the four of his cave. Place 0x0C is the prison, where Fox wakes
 * up after the queen's scene; the jump from the Fortress leaves wrong pictures and lights there, a new start does not. */
void hookWarp(int place, int fade) {
    int map = st.mission >= 0 && ASSETS->options & O_MENU ? ASSETS->mission[st.mission].map : -1;
    int cave = place == 0x1D || place == 0x1E || place == 0x36 || place == 0x5C;
    if (map >= 0 && (place == 0x12 || (map == 28 && !cave))) st.over = 1;
    else if (map == 12 && place == 0x0C) {
        const u16 *bits = ASSETS->mission[st.mission].bits;
        mainStartMap(16, 0, 1, -1);  /* this is a new game: the powers have to be given again */
        for (; bits && bits[0] != 0xFFFF; bits += 2) if (!(bits[0] & 0xE000)) mainSetBits(bits[0], bits[1]);
        for (bits = ASSETS->prison; bits && bits[0] != 0xFFFF; bits += 2) mainSetBits(bits[0], bits[1]);
    }
    else FN(0x800558EC, void, int, int)(place, fade);
}

/* in place of the drawing of the 2002 world map display */
void hookMenu(void) {
    int n = G(s8, 0x803C72CA), timer = G(u16, 0x803C72C6), i;
    const Mission *m;
    setup();
    if (n < 0 || n >= (int)ASSETS->missions) n = 0;
    m = &ASSETS->mission[n];
    st.frames++;
    pic1(T_LOGO, 28, 398, 255);
    textMid(ASSETS->str[S_COPYRIGHT], 330, 416, 1.f, 0xE0E8F0FF);
    plate(m->name, 321, 352, 296);
    if (!timer) {
        st.shown = 0;
        pic1(T_CHOOSE, 34, 40, 255);
        pic1(T_ROTATE, 440, 24, 255);
    } else {
        int a = timer * 15 > 255 ? 255 : timer * 15;
        st.shown += 2;
        window(28, 28, 420, 236, a);
        if (st.shown > 30) lines(m->brief, 238, 44, .92f, 17.5f, 0xFFFFFFFF, st.shown - 30);
        if (m->face >= 0) {
            int f = m->face + (m->frames > 1 ? (st.frames / 6) % m->frames : 0);
            box(476, 38, 140, 162, 0x10406000 | a);
            pic(f, 482, 52, 128, 128, a * (75 + rnd(8)) / 100);
        }
        if (T(T_NOISE)) {
            f32 u = rnd(30), v = rnd(30);
            quad(T(T_NOISE), 476, 38, 140, 162, u, v, u + 34, v + 34, 0x80C0E000 | (a / 7), 0);
        }
        for (i = 0; i < 162; i += 4) box(476, 38 + i, 140, 2, 0x2868A000 | (a * (60 + rnd(20)) / 255));
        frame(476, 38, 140, 162, a);
        pic1(T_HOLO, 540, 172, a);
    }
}

/* in place of the box for the name of a place: not needed on the level select */
void hookPlace(void *a, void *b, void *c) {
    if (!G(u8, 0x803C72CE)) FN(0x801290A4, void, void *, void *, void *)(a, b, c);
}

/* ---------------------------------------------------------------- status display */
static void bar(f32 x, f32 y, int part, int whole, int n, int a) {
    f32 full = 56, w = whole > 0 ? full * part / whole : 0;
    char s[2] = { '1' + n, 0 };
    pic1(T_BAR, x + 12, y, a);
    if (w > full) w = full;
    if (w > 0) quad(T(T_CELL), x + 24, y + 5, w, 9, 0, 0, w, 9, 0xFFFFFF00 | a, 0);
    pic1(T_SNOW, x, y, a);
    text(s, x + 17, y + 3, .8f, 0xFFFFFF00 | a, -1);
}
static void counter(int icon, const char *label, f32 x, f32 y, int value, int a) {
    char buffer[8];
    pic(T_RIBBON, x, y, 78, 13, a);
    text(label, x + 74 - textWidth(label, .62f, -1), y + 1, .62f, 0xFFFFFF00 | a, -1);
    pic(icon, x, y + 7, 26, 26, a);
    text(number(buffer + 4, value, 3), x + 30, y + 13, 1.25f, 0xFFFFFF00 | a, -1);
}
static void status(int a) {
    s32 *v = (s32 *)0x80392EC0;  /* life, scarabs and so on as the shipped display keeps them */
    int life = v[0], most = v[7] / 4, i;
    if (most > 14) most = 14;
    pic(T_PFRAME, 25, 23, 88, 62, a);
    pic(T_RIBBON, 88, 32, 72, 16, a);
    text(ASSETS->str[S_STATUS], 98, 33, .85f, 0xFFFFFF00 | a, -1);
    if (T(T_FOX)) quad(T(T_FOX), 40, 14, 54, 65, 0, 0, tw(T_FOX), 78, 0xFFFFFF00 | a, 0);
    for (i = 0; i < most; i++) {
        int part = life - 4 * i;
        f32 x = 109 + 20 * (i % 7), y = 56 + 20 * (i / 7);
        pic(T_PIP, x, y, 18, 18, a);
        if (part > 0) pic(T_BADGE, x + 2, y + 2, 14, 14, part >= 4 ? a : a * part / 5);
    }
    /* two bars: the staff's energy fills the first, then the second */
    { int whole = v[8] > 1 ? v[8] / 2 : 1;
      bar(20, 95, v[2] > whole ? whole : v[2], whole, 0, a);
      bar(20, 117, v[2] > whole ? v[2] - whole : 0, whole, 1, a); }
    counter(T_SCARAB, ASSETS->str[S_SCARABS], 542, 432, v[3], a);
}
/* The display before E3: painted head, a star for four points of life, a thin bar. Places after the B-roll film. */
static void statusEarly(int a) {
    s32 *v = (s32 *)0x80392EC0;
    int most = v[7] / 4, whole = v[8] > 0 ? v[8] : 1, full = v[2] > whole ? whole : v[2] < 0 ? 0 : v[2], i;
    if (most > 14) most = 14;
    pic1(T_FOX, 20, 8, a);
    for (i = 0; i < most; i++) {
        int part = v[0] - 4 * i;
        pic1(T_STAR0 + (part < 0 ? 0 : part > 4 ? 4 : part), 90 + 20 * (i % 7), 18 + 21 * (i / 7), a);
    }
    pic1(T_LINE, 26, 99, a);
    full = 8 + 58 * full / whole;  /* the knob at the left end is always bright */
    if (T(T_LINEFULL)) quad(T(T_LINEFULL), 26, 99, full, 14, 0, 0, full, 14, 0xFFFFFF00 | a, 0);
}
/* The film shows one picture for each place, with its lower edge at the same height. */
static void mapEarly(int a) {
    u8 *player = objGetPlayer();
    int map, n;
    if (!player) return;
    map = FN(0x8005B864, s32, f32, f32)(*(f32 *)(player + 0xC), *(f32 *)(player + 0x14)) & 255;
    n = map == 7 ? T_MAPHOLLOW : map == 12 ? T_MAPFORT : map == 10 ? T_MAPWASTES : -1;
    if (n >= 0) pic1(n, 54 - tw(n) / 2, 458 - th(n), a);
}
static void sticks(int a) {
    pic1(T_TFRAME, 503, 30, a);
    pic(T_STAFF, 512, 38, 28, 32, a); pic(T_PACK, 578, 38, 28, 32, a); pic(T_TRICKY, 547, 74, 30, 28, a);
    pic(T_CSTICK, 551, 45, 17, 17, a);
    pic1(T_ARROWH, 541, 48, a); quad(T(T_ARROWH), 569, 48, 9, 11, 9, 0, 0, 11, 0xFFFFFF00 | a, 0);
    pic1(T_ARROWV, 554, 64, a);
}
/* The item that is ready to be used: the game keeps its picture for the Y button. */
/* A picture between two heights of the screen; what lies above or below is cut off. */
static __attribute__((noinline)) void clipped(void *tex, f32 x, f32 y, f32 w, f32 h, f32 top, f32 low, int a) {
    f32 tw = *(u16 *)((u8 *)tex + 10), th = *(u16 *)((u8 *)tex + 12), y0 = y < top ? top : y, y1 = y + h > low ? low : y + h;
    if (y1 > y0) quad(tex, x, y0, w, y1 - y0, 0, (y0 - y) * th / h, tw, (y1 - y) * th / h, 0xFFFFFF00 | a, 0);
}
/* The open list of the C-stick: three places, the chosen thing in the middle, and a window that tells what it is.
 * 2002 keeps the things in tables of 64: picture, number of the description, can it be used, how many. */
/* Tricky's command Distract. The disc of 2002 has the command, but neither its line in the list nor its picture (number 464).
 * The line takes the place of the ball, which no mission has. The list at the boss was HEEL and DISTRACT in the recording. */
enum { DISTRACT = 0x3FB };
static void commands(int boss) {
    static const s16 line[8] = { 4, -1, 2, 463, 463, 3, DISTRACT, 0 };  /* bit of the command, -, its number, pictures, old text, name */
    volatile s16 *all = (s16 *)0x8030A3B0;
    int i;
    for (i = 0; i < 8; i++) all[8 + i] = line[i];
    all[16] = boss ? 0 : 2;  /* Find */
    all[32] = boss ? 0 : 8;  /* Guard */
    if (boss && !mainGetBits(0xDD)) mainSetBits(0xDD, 1);  /* Heel */
}
static void list(int a, int count) {
    int full = G(s16, 0x803C5426), i, id, page = S_ITEMS;
    int chosen = G(s16, 0x803C73F4), move = G(s16, 0x803C72E4);
    f32 top = 82, low = top + 170.f * (full > 0 ? G(s16, 0x803C7416) : 1) / (full > 0 ? full : 1);
    void **icon = (void **)(0x80392368 + 0x9BC);
    const s16 *help = (s16 *)(0x80392368 + 0x5BC), *name = (s16 *)(0x80392368 + 0x53C);
    const u8 *usable = (u8 *)(0x80392368 + 0x47C), *many = (u8 *)(0x80392368 + 0x43C);
    char buffer[8];
    if (name[0] >= 0x3FD && name[0] <= 0x403) page = S_MAGIC;
    if (name[0] >= 0x3F7 && name[0] <= 0x3FC) page = S_TRICKY;
    pic1(T_RIBBON, 454, 24, a); text(ASSETS->str[page], 458, 23, .85f, 0xFFFFFF00 | a, -1);
    quad(T(T_ARROWH), 489, 45, 9, 11, 0, 0, 9, 11, 0xFFFFFF00 | a, 0);
    pic(T_CSTICK, 500, 42, 17, 17, a);
    quad(T(T_ARROWH), 519, 45, 9, 11, 9, 0, 0, 11, 0xFFFFFF00 | a, 0);
    box(548, top, 68, low - top, 0x2848A000 | (a * 180 / 255));
    box(544, top, 4, low - top, 0xE8F4FF00 | a); box(616, top, 4, low - top, 0xE8F4FF00 | a);
    box(549, top, 1, low - top, 0x1860C000 | a); box(614, top, 1, low - top, 0x1860C000 | a);
    pic1(T_LHEAD, 538, 16, a); pic1(T_LFOOT, 538, low - 4, a);
    pic(page == S_MAGIC ? T_STAFF : page == S_TRICKY ? T_TRICKY : T_PACK, 566, 30, 32, 36, a);
    if (count <= 0 || G(s32, 0x803C73F0) <= 0) return;
    for (i = -2; i <= 2; i++) {
        int n = chosen + i, all = G(s32, 0x803C73F0);
        f32 y = top + 63 + (i * 50 + move) * 1.1f;
        while (n < 0) n += all;
        while (n >= all) n -= all;
        if (n >= count || n > 63 || !icon[n] || (all <= 3 && (i == 2 || i == -2) && !move)) continue;
        clipped(name[n] == DISTRACT ? T(T_DISTRACT) : icon[n], 560, y, 44, 44, top, low, usable[n] ? a : a * 110 / 255);
        if (many[n] > 1 && y > top && y + 44 < low) text(number(buffer + 6, many[n], many[n] > 9 ? 2 : 1), 598, y + 28, .85f, 0xFFFFFF00 | a, -1);
    }
    if (low < top + 116) return;
    pic1(T_LMARK, 552, top + 59, a);
    pic(T_CSTICK, 526, top + 76, 17, 17, a);
    quad(T(T_ARROWV), 529, top + 66, 11, 9, 0, 9, 11, 0, 0xFFFFFF00 | a, 0); pic1(T_ARROWV, 529, top + 94, a);
    if (chosen < 0 || chosen >= count) return;
    id = help[chosen];
    if (id >= 0 && id < 112 && ASSETS->help[id]) {
        const char *s = ASSETS->help[id];
        int rows = 1;
        for (i = 0; s[i]; i++) rows += s[i] == '\n';
        window(125, 410 - 18 * rows - 34, 390, 18 * rows + 34, a);
        lines(s, 320, 418 - 18 * rows - 34, 1.f, 18, 0xFFFFFF00 | a, -1);
        text(ASSETS->str[S_PRESS], 307 - textWidth(ASSETS->str[S_PRESS], 1.f, -1) * .5f, 386, 1.f, 0xFFFFFF00 | a, -1);
        pic(T_A, 313 + textWidth(ASSETS->str[S_PRESS], 1.f, -1) * .5f, 384, 20, 20, a);
    }
}
static int step(int value, int to, int by) {
    if (value < to) return value + by > to ? to : value + by;
    return value - by < to ? to : value - by;
}
/* What Fox can use with A: the camera still looks up the number of the old text for the thing it has marked (s16 0x8C of the
 * definition of an object), but nothing in 2002 asks for it. The window opens downwards and closes the same way. */
static void offer(int a, int allowed) {
    int id = allowed ? G(s16, 0x803C5358) : -1, i, rows = 1;
    const f32 x = 138, y = 325, w = 368, full = 130;
    const char *s;
    if (id < 0 || id >= 112 || !ASSETS->help[id]) id = -1;
    if (!st.grown) st.thing = id;
    st.grown = step(st.grown, id >= 0 && id == st.thing ? (int)full : 0, 6);
    if (st.thing < 0 || st.grown < 12) return;
    s = ASSETS->help[st.thing];
    for (i = 0; s[i]; i++) rows += s[i] == '\n';
    window(x, y, w, st.grown, a);
    /* as many rows as the window has room for */
    for (i = 0, id = 0; s[i] && y + 14 + 18 * (id + 1) < y + st.grown; i++) id += s[i] == '\n';
    if (st.grown > 34) lines(s, x + w * .5f, y + 14, 1.f, 18, 0xFFFFFF00 | a, i);
    if (st.grown < 36 + 18 * rows) return;
    text(ASSETS->str[S_PRESS], x + w * .5f - 13 - textWidth(ASSETS->str[S_PRESS], 1.f, -1) * .5f, y + 20 + 18 * rows, 1.f, 0xFFFFFF00 | a, -1);
    pic(T_A, x + w * .5f - 7 + textWidth(ASSETS->str[S_PRESS], 1.f, -1) * .5f, y + 18 + 18 * rows, 20, 20, a);
}
static void active(int a) {
    void *icon = (void *)G(u32, 0x803C73B0);
    int aims = G(s16, 0x803C72FA) == 6;  /* A fires */
    /* in the recordings the box shows the command that Tricky follows; 2002 has a round picture at the top for it */
    if (!aims && G(u32, 0x803C7378)) icon = G(s16, 0x803C7374) == 2 ? T(T_DISTRACT) : (void *)G(u32, 0x803C7378);
    else if (!aims && (G(s16, 0x803C73B6) <= 0 || !icon)) return;
    pic1(T_ACTIVE, 531, 358, a);
    if (aims) pic(T_BOLT, 547, 376, 57, 43, a);
    else quad(icon, 556, 372, 42, 42, 0, 0, *(u16 *)((u8 *)icon + 10), *(u16 *)((u8 *)icon + 12), 0xFFFFFF00 | a, 0);
    text(ASSETS->str[S_ACTIVE], 616 - textWidth(ASSETS->str[S_ACTIVE], .85f, -1), 418, .85f, 0xFFFFFF00 | a, -1);
}
static int cameraMode(void) {
    u32 *table = *(u32 **)G(u32, 0x803C6580);
    return ((int (*)(void))table[4])();
}
#ifdef WALK
void hookWarp(int place, int fade);
/* for tests without pictures: pushes Fox along a list of points at the speed of a run (walls stop him as usual) and
 * leaves values that `tools/emu.py gc --watch` can read */
#ifndef PROBE  /* the sixth value: health, most health */
#define PROBE **(u32 **)(*(u8 **)(fox + 0xB8) + 0x358)
#endif
/* the nearest object with this number of an old text, x and z as two s16 (for PROBE) */
#ifdef NEAR
static u32 near(const u8 *fox, int id) {
    s32 first, count; u32 best = 0; f32 least = 1e9f;
    u8 **all = FN(0x8002FD20, u8 **, s32 *, s32 *)(&first, &count);
    for (; first < count; first++) {
        const u8 *o = all[first], *def = o ? *(u8 **)(o + 0x50) : 0;
        f32 x, z;
        if (!def || *(s16 *)(def + 0x8C) != id) continue;
        x = *(f32 *)(o + 0xC) - *(f32 *)(fox + 0xC); z = *(f32 *)(o + 0x14) - *(f32 *)(fox + 0x14);
        if (x * x + z * z < least) { least = x * x + z * z; best = (u32)(s32)*(f32 *)(o + 0xC) << 16 | ((s32)*(f32 *)(o + 0x14) & 0xFFFF); }
    }
    return best;
}
#endif
#ifdef BOT  /* a file with `static void bot(u8 *fox)`: a test player, called in every frame */
#include BOT
#endif
static void walk(void) {
    static const s16 way[][2] = { WALK };
    static int at;
    u8 *fox = objGetPlayer();
    u32 *out = (u32 *)0x803E9F00;
    f32 *v = (f32 *)(fox + 12), dx, dz, d;
    int i;
    if (!fox || st.mission < 0) return;
    for (i = 0; i < 3; i++) out[i] = ((u32 *)v)[i];
    out[3] = st.mission << 24 | at << 16 | *(u16 *)(fox + 0xB0);
    out[4] = G(u8, 0x803C6B94) << 16 | cameraMode();
    out[5] = PROBE;
#ifdef BOT
    bot(fox);
#endif
#ifdef EVENTS  /* { frame of the mission, game bit } in order; bit 0 leaves one point of health */
    {
        static const u16 events[][2] = { EVENTS };
        static int next;
        if (next < (int)(sizeof events / sizeof *events) && st.frames >= events[next][0]) {
            if (events[next][1] & 0x8000) hookWarp(events[next][1] & 0xFFF, 0);  /* warp */
            else if (events[next][1]) mainSetBits(events[next][1], 1);
            else **(u8 **)(*(u8 **)(fox + 0xB8) + 0x358) = 1;
            next++;
        }
    }
#endif
#ifdef YAW  /* { frame, direction }: turns Fox */
    { static const s16 yaw[] = { YAW }; if (st.frames >= yaw[0] && st.frames < yaw[0] + 30) *(s16 *)(*(u8 **)(fox + 0xB8) + 0x444) = yaw[1]; }
#endif
    if (st.frames < 200 || at >= (int)(sizeof way / sizeof *way) || (*(u16 *)(fox + 0xB0) & 0x1000)) return;
    if (way[at][0] == -1) { if (st.frames >= way[at][1]) at++; return; }  /* { -1, frame }: wait */
    dx = way[at][0] - v[0]; dz = way[at][1] - v[2];
    d = dx * dx + dz * dz;
    if (d < 400) { at++; return; }
    d = FN(0x80290BC8, f32, f32)(d);
    v[0] += 2.2f * dx / d; v[2] += 2.2f * dz / d;
}
#endif
/* What a button does: its picture and the word on a line with a curled end, one label a little to the right of the other. */
static void action(int button, const char *word, f32 x, f32 y, f32 line, int a) {
    f32 end = x + 24 + textWidth(word, .9f, -1) - 8;
    quad(T(T_TAIL), x + 17, line + 8, end - x - 17, 10, 0, 0, 1, 10, 0xFFFFFF00 | a, 0);
    pic1(T_TAIL, end, line + 8, a);
    pic(button, x, y, 20, 20, a);
    text(word, x + 24, line, .9f, 0xFFFFFF00 | a, -1);
}

void hookHud(void *a, void *b, void *c) {
    int alpha = (int)G(f32, 0x803C7380), i, fight, mode, open, items;
    s32 *now = (s32 *)0x80392EC0;
    static const u8 watched[4] = { 0, 2, 3, 7 };
    setup();
    st.frames++;
#ifdef WALK
    walk();
#endif
    if (alpha > 255) alpha = 255;
    if (st.first && st.mission >= 0 && objGetPlayer()) {
        st.first = 0;
        state(ASSETS->mission[st.mission].map, ASSETS->mission[st.mission].bits, 0x2000);
    }
    if (ASSETS->options & O_HUD && st.mission >= 0 && objGetPlayer()) commands(ASSETS->mission[st.mission].map == 28);
    mode = cameraMode();
    fight = (st.mission != -1 || ASSETS->options & O_EARLY) && (mode == 0x46 || mode == 0x49 || mode == 0x4C);  /* 4C: the boss */
    /* the status comes up in a fight, when one of its values changes and at the start of a mission */
    for (i = 0; i < 4; i++)
        if (st.last[i] != now[watched[i]]) { st.last[i] = now[watched[i]]; st.shown = 240; }
    if (st.shown) st.shown--;
    st.status = step(st.status, fight || st.shown ? 255 : 0, 16);
    st.bars = step(st.bars, fight ? 47 : 0, 3);
    if ((ASSETS->options & O_LETTERBOX) && st.bars) {
        box(0, 0, 640, st.bars, 0x000000FF); box(0, 480 - st.bars, 640, st.bars, 0x000000FF);
    }
    open = G(s16, 0x803C72E6);
    items = G(s32, 0x803C73F0);
    if (ASSETS->options & O_HUD) G(s16, 0x803C72E6) = 0;  /* 2002 does not draw its list */
    FN(0x8011F570, void, void *, void *, void *)(a, b, c);
    if (ASSETS->options & O_HUD) {
        G(s16, 0x803C72E6) = open;
        if (open && items < 3) G(s32, 0x803C73F0) = 3;  /* 2002 fills short lists up while it draws them */
    }
    if (G(u8, 0x803C72CE)) return;
    if ((ASSETS->options & O_EARLY) && alpha > 0) {
        if (st.status) statusEarly(alpha * st.status / 255);
        if (!fight) mapEarly(alpha);  /* the film has no map in the fight */
    }
    if ((ASSETS->options & O_HUD) && alpha > 0) {
        if (st.status) status(alpha * st.status / 255);
        if (open < 255) sticks(alpha * (255 - open) / 255);
        if (open) list(alpha * open / 255, items);
        offer(alpha, !open && !fight && !st.paused && G(u16, 0x803C5430) == 0xFFFF && objGetPlayer()
              && !(*(u16 *)((u8 *)objGetPlayer() + 0xB0) & 0x1000));  /* not in a scene */
        active(alpha);
        if (!open) {
            i = G(s16, 0x803C72FA);  /* what A does, in the numbers of 2002 */
            if (i >= 2 && i <= 6) {
                const char *word = ASSETS->str[S_ACTIONS];
                while (--i > 1) while (*word++);
                if (*word) action(T_A, word, 347, 25, 28.5f, alpha);
            }
            if (G(u8, 0x803C72FC) == 10 || (objGetPlayer() && FN(0x802940B0, s32, void *)(objGetPlayer()) == 0x40))  /* or Fox is a SharpClaw */
                action(T_B, ASSETS->str[S_CANCEL], 368, 47, 47, alpha);
        }
        if (st.mission >= 0 && ASSETS->mission[st.mission].map == 7) pic1(T_MAP, 18, 368, alpha);
    }
    if (ASSETS->options & O_WINDOW) {
        u8 *w = FN(0x80016B28, u8 *, u32)(0x7C);
        static int scene;  /* stays until the words have faded, also when Fox can already move */
        int none = G(u16, 0x803C5430) == 0xFFFF || !G(s16, 0x803C7410);
        if (st.mission >= 0 && objGetPlayer() && *(u16 *)((u8 *)objGetPlayer() + 0xB0) & 0x1000) scene = 1;
        else if (none || st.mission < 0) scene = 0;
        /* the box for speech is one line high in 2002 and cuts the second line of a longer text */
        *(u16 *)(w + 4) = *(u16 *)(w + 6) = *(u16 *)(w + 10) = scene ? 56 : 25;
        if (none) goto shown;
        int k = G(s16, 0x803C7410);
        if (k > 255) k = 255;
        if (scene)  /* only the words */
            pic(T_A, *(s16 *)(w + 0x14) + *(u16 *)(w + 2) + 4, *(s16 *)(w + 0x16) + *(u16 *)(w + 10) - 16, 16, 16, k);
        else {
            window(*(s16 *)(w + 0x14) - 14, *(s16 *)(w + 0x16) - 10, *(u16 *)(w + 2) + 28, *(u16 *)(w + 10) + 44, k);
        text(ASSETS->str[S_PRESS], *(s16 *)(w + 0x14) + *(u16 *)(w + 2) / 2 - 13 - textWidth(ASSETS->str[S_PRESS], 1.f, -1) * .5f, *(s16 *)(w + 0x16) + *(u16 *)(w + 10) + 10,
             1.f, 0xFFFFFF00 | k, -1);
        pic(T_A, *(s16 *)(w + 0x14) + *(u16 *)(w + 2) / 2 - 7 + textWidth(ASSETS->str[S_PRESS], 1.f, -1) * .5f, *(s16 *)(w + 0x16) + *(u16 *)(w + 10) + 8, 20, 20, k);
        }
    }
shown:;
    if (ASSETS->options & O_DEBUG) {
        if (st.mission >= 0 && padGetPressed(0) & 0x10)
            state(ASSETS->mission[st.mission].map, ASSETS->mission[st.mission].bits, 0x4000);
        char buffer[8];
        text(number(buffer + 6, mode, 3), 300, 60, 1.f, 0xFFFF00FF, -1);
        text(number(buffer + 6, FN(0x800FECC4, u8, void)(), 3), 340, 60, 1.f, 0xFFFF00FF, -1);
        text(number(buffer + 6, G(u16, 0x803C5430), 5), 380, 60, 1.f, 0xFFFF00FF, -1);
    }
    if (st.paused) {
        window(150, 190, 340, 84, 255);
        textMid(ASSETS->str[S_PAUSED], 320, 204, 1.f, 0xFFFFFFFF);
        textMid(ASSETS->str[S_QUIT], 320, 240, 1.f, 0xFFFFFFFF);
    }
}

/* once a frame, before the menus of the shipped display: START leads back to the level select */
void hookControl(void) {
    /* the boss is beaten (game bit 0x311) and his last scene is over */
    if (st.mission >= 0 && ASSETS->mission[st.mission].map == 28 && objGetPlayer() && mainGetBits(0x311)) {
        if (*(u16 *)((u8 *)objGetPlayer() + 0xB0) & 0x1000) st.won = 1;
        else if (st.won) st.over = 1;
    }
    if (st.over) {
        st.over = 0; st.won = 0; st.paused = 0;
        leave();
        return;
    }
    /* The panel promises the staff at the left, things at the right and Tricky below. 2002 opens the list that was open last,
     * whatever the direction; so this sets which one that was, while the list is closed. */
    if ((ASSETS->options & O_HUD) && G(s16, 0x803C7416) == 0) {
        int x = (s8)FN(0x800145DC, u32, int)(0), y = (s8)FN(0x80014594, u32, int)(0),  /* unsigned bytes */
            ax = x < 0 ? -x : x, ay = y < 0 ? -y : y;
        if (ax > 20 || ay > 20) {
            if (ax >= ay) G(s8, 0x803C73F6) = x < 0;
            else if (y < 0) G(s8, 0x803C73F6) = 2;
        }
    }
    if ((ASSETS->options & O_MENU) && st.mission >= 0 && objGetPlayer()) {
        u32 pressed = padGetPressed(0);
        if (st.paused) {
            padDisableButtons(0, 0xFFFF);
            if (pressed & 0x1200) { st.paused = 0; timeStop(0); }
            else if (pressed & 0x100) {
                timeStop(0);
                leave();
            }
        } else if (pressed & 0x1000) {
            padDisableButtons(0, 0x1000);
            st.paused = 1; timeStop(1); timeStopKeepsDisplay(1);  /* or this function is not called any more */
        }
    }
    FN(0x80125EA4, void, void)();
}

/* in place of padUpdate, with the option to lock on with Y: Y and the L trigger change places */
void hookPads(void) {
    static const u32 buttons[3] = { 0x80328900, 0x80328910, 0x80328920 };  /* held, released, pressed */
    static const u32 triggers[3] = { 0x803C644C, 0x803C6454, 0x803C645C };
    int i;
    FN(0x800148DC, void, void)();
    for (i = 0; i < 3; i++) {
        u32 b = G(u32, buttons[i]), t = G(u16, triggers[i]);
        G(u32, buttons[i]) = (b & ~0x800) | (t & 0x40 ? 0x800 : 0);
        G(u16, triggers[i]) = (t & ~0x40) | (b & 0x800 ? 0x40 : 0);
    }
}

/* A beaten enemy goes in a red cloud in the recording, in a burst of white and violet rays in 2002. In place of the call that makes
 * the rays; `gone` goes from 1 to 2 while the enemy fades. The particles are the game's own: a soft round light (picture 0x605). */
typedef struct {
    void *object; s32 sequence, life; s16 turn[4]; f32 scale, place[3], speed[3], offset[3], size;
    s16 unused, picture; u32 flags, flags2, end[3]; u16 color[3]; u8 id, unused2, alpha, param[3];
} Particle;
static f32 around(f32 range) { return FN(0x80023940, int, int, int)(-100, 100) * .01f * range; }
static void glow(u8 *o, f32 wide, f32 up, f32 size, u32 red, u32 green, u32 blue, int life) {
    Particle p;
    u8 *b = (u8 *)&p;
    unsigned i;
    void ***all = *(void ****)0x803C65A8;
    for (i = 0; i < sizeof p; i++) b[i] = 0;
    p.object = o; p.sequence = -1; p.life = life; p.scale = 1; p.size = size;
    p.offset[0] = *(f32 *)(o + 0x18) + around(wide);
    p.offset[1] = *(f32 *)(o + 0x1C) + up;
    p.offset[2] = *(f32 *)(o + 0x20) + around(wide);
    p.speed[1] = .15f;
    p.picture = 0x605; p.flags = 0x20280101; p.flags2 = 0x820;
    p.color[0] = red << 8; p.color[1] = green << 8; p.color[2] = blue << 8;
    p.end[0] = red << 7; p.end[1] = green << 6; p.end[2] = blue << 6;
    p.id = 0xCF; p.alpha = 70;
    ((int (*)(void *, int, int, int))(*all)[2])(&p, -1, 0x7CF, 0);
}
void hookBurst(u8 *o, f32 size, int kind, f32 gone, void *light) {
    int t = (int)((gone - 1) * 100);
    if (t < 0 || t > 85) return;
    if (t < 25) glow(o, 14, 20 + around(16), .02f, 255, 60, 30, 14);
    else {
        glow(o, 12, 18 + around(14), .05f, 255, 40, 24, 14);
        glow(o, 6, 16 + around(8), .028f, 255, 130, 70, 10);
    }
    glow(o, 34, 24 + around(30), .004f, 255, 70, 50, 24);
}

/* in place of gametextShow for "Boss Galdon": 2002 writes it again whenever Fox is swallowed or comes out, the recording does not */
void hookName(int message) {
    if (!st.named) st.named = st.frames;
    if (st.frames <= st.named + 600) FN(0x80015FF4, void, int)(message);
}

void *const table[] __attribute__((section(".head"), used)) = {
    (void *)0x45323031, hookBoot, hookStart, hookMenu, hookPlace, hookHud, hookControl, hookPads, hookWarp, hookBurst, hookName };
