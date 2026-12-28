/* Code that spaceworld.py adds to the shipped main.dol. Freestanding C, linked at 0x803E4000.
 * It draws the mission menu and the displays of the version of August 2001 (Space World) with the
 * pictures that are still in the disc's texture banks, and starts the three missions of that show.
 *
 * clang --target=powerpc-unknown-eabi -mcpu=750 -O2 -ffreestanding -fno-builtin -fno-pic \
 *       -fno-zero-initialized-in-bss -fno-jump-tables -c payload_sw.c -o payload.o
 * ld.lld -T payload_2001.ld payload.o -o payload.elf && llvm-objcopy -O binary payload.elf payload_sw.bin */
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
} Assets;
enum { O_HUD = 1, O_MAP = 2, O_STAFF = 4, O_WINDOW = 8, O_MENU = 16, O_DEBUG = 32 };
enum { S_COPYRIGHT, S_PLAY, S_RETURN, S_QUIT, S_STATUS, S_SCARABS, S_PRESS, S_SPEAKER, S_PAUSED };
/* numbers of the pictures, the same order as TEXTURES in the script */
enum { T_CHOOSE, T_ROTATE, T_CONFIRM, T_LOGO, T_NOISE, T_WINGL, T_PLATEL, T_PLATER, T_WINGR, T_PLATEM, T_A, T_MAP,
       T_PANEL, T_CSTICK, T_SCARAB, T_BIG, T_SMALL = T_BIG + 5, T_STAR = T_SMALL + 5,
       T_EDGEBOTTOM, T_EDGETOP, T_EMPTY, T_FULL, T_FULLEND, T_CAPL, T_CAPR,
       T_FCAP, T_FFULL, T_FFULLEND, T_FEMPTY, T_CIRCLE, T_BOMB, T_ARWING, T_DOT, T_RING, T_PLANET,
       T_COUNT, T_CORNER = T_COUNT + 4, T_SIDE, T_TOP };

#define mainGetBits FN(0x80021AD4, u32, u32)
#define mainSetBits FN(0x80021BEC, void, u32, u32)
#define padGetPressed FN(0x800147CC, u32, u32)
#define padDisableButtons FN(0x80014520, void, u32, u32)
#define objGetPlayer FN(0x8002D810, void *, void)
#define mainStartMap FN(0x80022154, void, s32, s32, s32, s32)
#define mapGetFolder FN(0x80049B14, s32, s32)
#define folderLoad FN(0x80046068, void, s32, u32)
#define timeStop FN(0x80021FF8, void, s32)
#define sfxPlay FN(0x8000BB28, u32, void *, u32)

static struct {
    s32 ready, mission, paused, frames, shown, status, plate, sure, scene, wait, tricky; u32 rnd;
} st = { 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 12345 };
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
static void quad(void *tex, f32 x, f32 y, f32 w, f32 h, f32 u0, f32 v0, f32 u1, f32 v1, u32 rgba, f32 skew) {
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
    FN(0x80259A6C, void, u32)(0); FN(0x80258150, void, u32)(0);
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
static void pic(int n, f32 x, f32 y, f32 w, f32 h, int alpha) {
    if (T(n)) quad(T(n), x, y, w, h, 0, 0, tw(n), th(n), 0xFFFFFF00 | (alpha & 255), 0);
}
static void pic1(int n, f32 x, f32 y, int alpha) { pic(n, x, y, tw(n), th(n), alpha); }
static void box(f32 x, f32 y, f32 w, f32 h, u32 rgba) { quad(0, x, y, w, h, 0, 0, 0, 0, rgba, 0); }

static f32 textWidth(const char *s, f32 size, int count) {
    f32 w = 0;
    for (; *s && *s != '\n' && count; s++, count--) w += ASSETS->glyph[*s & 127].adv * size;
    return w;
}
/* The slanted font of 2001: 16 texels high. count: letters to show, -1 = all. Returns the letters drawn. */
static int text(const char *s, f32 x, f32 y, f32 size, u32 rgba, int count) {
    f32 left = x; int n = 0;
    for (; *s && n != count; s++, n++) {
        const Glyph *g = &ASSETS->glyph[*s & 127];
        if (*s == '\n') { x = left; y += 17.f * size; continue; }
        if (g->w && T(g->tex)) quad(T(g->tex), x, y, g->w * size, 16.f * size, g->u, 0, g->u + g->w, 16, rgba, 0);
        x += g->adv * size;
    }
    return n;
}
static void textMid(const char *s, f32 x, f32 y, f32 size, u32 rgba) {
    text(s, x - textWidth(s, size, -1) * .5f, y, size, rgba, -1);
}
/* Lines in the middle of a window; count as in text(). */
static void lines(const char *s, f32 x, f32 y, f32 size, f32 step, u32 rgba, int count) {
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

/* A picture mirrored left to right (1), upside down (2) or both (3), stretched to w x h. */
static void flip(int n, f32 x, f32 y, f32 w, f32 h, int how, int a) {
    f32 u = tw(n), v = th(n);
    if (T(n)) quad(T(n), x, y, w, h, how & 1 ? u : 0, how & 2 ? v : 0, how & 1 ? 0 : u, how & 2 ? 0 : v,
                   0xFFFFFF00 | (a & 255), 0);
}
/* The window: a corner, a side and a top edge, each used on both sides. x, y, w, h: the outside. */
static void window(f32 x, f32 y, f32 w, f32 h, int a, int fill) {
    f32 cw = 24, ch = 26;
    if (fill) {
        flip(T_CORNER, x, y, cw, ch, 0, a); flip(T_CORNER, x + w - cw, y, cw, ch, 1, a);
        flip(T_CORNER, x, y + h - ch, cw, ch, 2, a); flip(T_CORNER, x + w - cw, y + h - ch, cw, ch, 3, a);
        flip(T_TOP, x + cw, y, w - 2 * cw, ch, 0, a); flip(T_TOP, x + cw, y + h - ch, w - 2 * cw, ch, 2, a);
        flip(T_SIDE, x, y + ch, cw, h - 2 * ch, 0, a); flip(T_SIDE, x + w - cw, y + ch, cw, h - 2 * ch, 1, a);
        box(x + cw, y + ch, w - 2 * cw, h - 2 * ch, 0x524A7B00 | (a * fill / 255));
    } else {  /* only the border: the outer 7 texels of the same pictures */
        int i;
        for (i = 0; i < 4; i++) {
            f32 cx = i & 1 ? x + w - cw : x, cy = i & 2 ? y + h - 7 : y;
            quad(T(T_CORNER), cx, cy, cw, 7, i & 1 ? cw : 0, i & 2 ? 7 : 0, i & 1 ? 0 : cw, i & 2 ? 0 : 7,
                 0xFFFFFF00 | a, 0);
            cx = i & 1 ? x + w - 7 : x; cy = i & 2 ? y + h - ch : y + 7;
            quad(T(T_CORNER), cx, cy, 7, ch - 7, i & 1 ? 7 : 0, i & 2 ? ch : 7, i & 1 ? 0 : 7, i & 2 ? 7 : ch,
                 0xFFFFFF00 | a, 0);
        }
        quad(T(T_TOP), x + cw, y, w - 2 * cw, 7, 0, 0, 1, 7, 0xFFFFFF00 | a, 0);
        quad(T(T_TOP), x + cw, y + h - 7, w - 2 * cw, 7, 0, 7, 1, 0, 0xFFFFFF00 | a, 0);
        quad(T(T_SIDE), x, y + ch, 7, h - 2 * ch, 0, 0, 7, 1, 0xFFFFFF00 | a, 0);
        quad(T(T_SIDE), x + w - 7, y + ch, 7, h - 2 * ch, 7, 0, 0, 1, 0xFFFFFF00 | a, 0);
    }
}
/* The plate with the name; closed (0 to 16) moves the two wings together until they are one shield. */
static void plate(const char *name, f32 cx, f32 y, f32 w, int closed) {
    f32 x, k = closed / 16.f, need = textWidth(name, 1.f, -1) + 40;
    if (w < need) w = need;
    w *= 1.f - k;
    x = cx - w * .5f;
    if (w > 26) {
        pic(T_PLATEM, x + 12, y, w - 24, 58, 255);
        pic1(T_PLATEL, x, y, 255); pic1(T_PLATER, x + w - 12, y, 255);
    }
    pic1(T_WINGL, x - 48 - 4 * k, y - 18, 255); pic1(T_WINGR, x + w - 4 + 4 * k, y - 18, 255);
    if (!closed) textMid(name, cx, y + 21, 1.f, 0xFFFFFFFF);
}

/* ---------------------------------------------------------------- mission menu */
static void state(const u16 *bits) {
    if (bits) for (; bits[0] != 0xFFFF; bits += 2) mainSetBits(bits[0], bits[1]);
}
static void toMenu(void) {
    u32 bit;
    st.mission = -1; st.paused = 0; st.frames = 0; st.plate = 0; st.sure = 0;
    mainStartMap(41, 0, 1, -1);
    for (bit = 0xA63; bit <= 0xA67; bit++) mainSetBits(bit, 1);
}
enum { SEEN = 0x18B };  /* game bit: Fox has the staff */
static void start(int n) {
    const Mission *m;
    if (n < 0 || n >= (int)ASSETS->missions) n = 0;
    m = &ASSETS->mission[n];
    st.mission = n; st.frames = 0; st.scene = 0; st.wait = 0; st.tricky = 0; st.plate = 0; st.sure = 0;
    mainStartMap(m->map, m->point, m->player, -1);
    state(m->bits);
    /* noon, as in the recording: otherwise the clock goes on from the menu, and the landing is at dusk */
    G(f32, 0x803C6C5C) = G(f32, 0x803C5110) = *FN(0x800E6C84, f32 *, void)() = 43200.f;
    if (m->map == 7) {
        mainSetBits(0x3EA, 1);  /* the gate to the queen is open in the recording: no wall in it ... */
        mainSetBits(0x2CF, 1); mainSetBits(0x2C0, 1);  /* ... and no scene with the guards in front of it */
#ifdef DEBUG
        if (ASSETS->options & O_DEBUG) mainSetBits(SEEN, 1);
#endif
        if (ASSETS->options & O_STAFF) mainSetBits(0x0B, 1);  /* no talk with Pepper after the landing */
    }
}
/* in place of mainStartMap, when the front end starts */
void hookBoot(void) {
    if (ASSETS->nmission) start(ASSETS->nmission - 1);  /* for tests: no menu */
    else toMenu();
}
/* in place of mapWarp in the world map */
void hookStart(void) { start(G(s8, 0x803C72CA)); }

/* in place of the drawing of the 2002 world map display */
void hookMenu(void) {
    int n = G(s8, 0x803C72CA), timer = G(u16, 0x803C72C6), i;
    const Mission *m;
    setup();
    if (n < 0 || n >= (int)ASSETS->missions) n = 0;
    m = &ASSETS->mission[n];
    st.frames++;
    if (!timer) { st.shown = 0; st.sure = 0; st.plate = 0; }
    else if (st.shown > 40 && (padGetPressed(0) & 0x100)) st.sure = 1;
    if (st.sure && st.plate < 16) st.plate++;
    textMid(ASSETS->str[S_COPYRIGHT], 320, 436, .92f, 0xE0E8F0FF);
    plate(m->name, 314, 362, 210, st.plate);
    if (!timer) {
        pic1(T_CHOOSE, 34, 40, 255);
        pic1(T_ROTATE, 440, 24, 255);
    } else {
        int a = timer * 15 > 255 ? 255 : timer * 15;
        st.shown += 2;
        window(28, 18, 396, 224, a, 200);
        if (st.shown > 30) lines(m->brief, 226, 48, .92f, 17.5f, 0xFFFFFF00 | a, st.shown - 30);
        for (i = 0; i < 172; i += 4) box(470, 24 + i, 154, 1, 0x60C8FF00 | (a * (20 + rnd(20)) / 255));
        window(464, 18, 166, 184, a, 0);
    }
}

/* ---------------------------------------------------------------- from the landing to the staff */
/* The recording cuts from the landing, through a white screen, to Krystal's message. The shipped game
 * lets Fox walk to the staff and press A. st.scene: 0 = landing, 1 = white, 2 = touch the staff, 3 = done */
enum { STAFF_X = -6350, STAFF_Y = -756, STAFF_Z = -3126 };
static void moveTo(u8 *p, f32 x, f32 y, f32 z) {
    static const u8 place[3] = { 0x0C, 0x18, 0x80 };  /* position, position in the world, last position */
    int i;
    for (i = 0; i < 3; i++) { f32 *v = (f32 *)(p + place[i]); v[0] = x; v[1] = y; v[2] = z; }
}
static int landing(void) {  /* 1: nothing else is drawn */
    u8 *p = objGetPlayer();
    int white;
    if (!(ASSETS->options & O_STAFF) || st.mission < 0 || ASSETS->mission[st.mission].map != 7 || !p) return 0;
    if (st.scene == 0) {  /* the game does not call this while the Arwing lands */
        if (*(u16 *)(p + 0xB0) & 0x1000) st.wait = 0;
        else if (++st.wait > 4) { st.scene = mainGetBits(SEEN) ? 3 : 1; st.wait = 0; }
    }
    if (st.scene == 3 && st.wait > 200 && !st.tricky) {
        if (*(u16 *)(p + 0xB0) & 0x1000) st.wait = 201;
        else if (++st.wait > 300) {
            st.tricky = 1;  /* in the recording he walks with Fox from here on */
            mainSetBits(0x4E4, 1); mainSetBits(0x4E5, 1);
#ifdef DEBUG
            if (ASSETS->options & O_DEBUG) { moveTo(p, -7240, -798, -2938); mainSetBits(0x22, 1); }
#endif
        }
    }
    if (!st.scene || st.wait > 200) return 0;
    st.wait++;
    white = st.wait * 10;
    if (st.scene == 1) {
        padDisableButtons(0, 0xFFFF);
        if (st.wait == 28) moveTo(p, STAFF_X, STAFF_Y, STAFF_Z);
        if (st.wait > 80) { st.scene = 2; st.wait = 30; }
    } else if (st.scene == 3) white = 255 - st.wait * 6;
    if (white > 255) white = 255;
    if (white > 0) box(0, 0, 640, 480, 0xF0F8FF00 | white);
    return white > 0;
}
/* in place of objIsActivated in the staff's update */
int hookStaff(void *staff) {
    if (st.scene == 2) { st.scene = 3; st.wait = 0; return 1; }
    return FN(0x8003B2D4, int, void *)(staff);
}

/* in place of the box for the name of a place: the recordings do not show one */
void hookPlace(void *a, void *b, void *c) { (void)a; (void)b; (void)c; }

/* ---------------------------------------------------------------- the display */
#ifdef DEBUG
static void debug(void);
#endif
static void gauge(f32 x, f32 y, f32 length, int part, int whole, int a) {
    f32 full = whole > 0 ? length * part / whole : 0;
    if (full > length) full = length;
    pic1(T_CAPL, x, y, a); pic1(T_CAPR, x + 8 + length, y, a);
    pic(T_EDGETOP, x + 8, y - 1, length, 6, a); pic(T_EDGEBOTTOM, x + 8, y + 17, length, 4, a);
    pic(T_EMPTY, x + 8, y + 5, length, 12, a);
    if (full >= 14) { pic(T_FULL, x + 8, y + 5, full - 14, 12, a); pic1(T_FULLEND, x + full - 6, y + 5, a); }
    else if (full > 0) quad(T(T_FULLEND), x + 8, y + 5, full, 12, 14 - full, 0, 14, 12, 0xFFFFFF00 | a, 0);
}
static int quarter(int life, int i) {
    int part = life - 4 * i;
    return part < 0 ? 0 : part > 4 ? 4 : part;
}
static void status(int a, int b) {  /* b: opacity of what is at the bottom, which the black bars of a scene hide */
    s32 *v = (s32 *)0x80392EC0;  /* life, staff energy, scarabs as the shipped display keeps them */
    int most = v[7] / 4, i;
    char buffer[8];
    if (most > 10) most = 10;
    for (i = 0; i < most; i++)
        if (!i) pic1(T_BIG + quarter(v[0], 0), 21, 19, a);
        else pic1(T_SMALL + quarter(v[0], i), 33.5f + 21 * i, 27, a);
    if (v[8] > 0) { gauge(50, 73, 100, v[2], v[8], a); pic1(T_STAR, 22, 67, a); }
    pic1(T_PANEL, 532, 57, a); pic1(T_CSTICK, 539, 111, a);
    if (b <= 0) return;
    pic1(T_SCARAB, 570, 394, b);
    text(number(buffer + 4, v[3], 3), 569, 435, 1.f, 0xFFFFFF00 | b, -1);
    if ((ASSETS->options & O_MAP) && st.mission >= 0 && ASSETS->mission[st.mission].map == 7) pic1(T_MAP, 28, 374, b);
}
/* in place of the 2002 display of the Arwing flight (0x80122474) */
void hookFlight(void *p, void *q, void *r) {
    void *ship = FN(0x8022FB48, void *, void)();
    int a, i, life, most, bombs, rings, wanted;
    f32 x, full;
    char buffer[8];
    setup();
    st.frames++;
    if (!ship) return;
    if (!(ASSETS->options & O_HUD)) { FN(0x80122474, void, void *, void *, void *)(p, q, r); return; }
    a = G(s16, 0x803C737C) + (G(u8, 0x803C7316) ? 8 : -8);  /* the shipped fade */
    if (a > 255) a = 255;
    if (a < 0) a = 0;
    G(s16, 0x803C737C) = a;
    life = FN(0x8022F954, int, void *)(ship); most = FN(0x8022F944, int, void *)(ship);
    bombs = FN(0x8022F938, int, void *)(ship);
    rings = FN(0x8022F8D8, int, void *)(ship); wanted = FN(0x8022F8CC, int, void *)(ship);
    if (rings > wanted) rings = wanted;
    if (life < 0) life = 0;
    full = most > 0 ? 34.f * life / most : 0;
    if (full > 34) full = 34;
    flip(T_FCAP, 43, 26, 10, 22, 0, a); flip(T_FCAP, 87, 26, 10, 22, 1, a);
    pic(T_FEMPTY, 53, 26, 34, 22, a);
    if (full > 0) quad(T(T_FFULLEND), 53, 26, full, 22, 34 - full, 0, 34, 22, 0xFFFFFF00 | a, 0);
    text(number(buffer + 6, FN(0x8022F914, int, void *)(ship), 3), 43, 56, 1.f, 0xFFFFFF00 | a, -1);
    for (i = 0; i < 3; i++) {
        pic1(T_CIRCLE, 88 + 26 * i, 49, a);
        if (i < bombs) pic1(T_BOMB, 93 + 26 * i, 55, a);
    }
    x = 568 - 20 * wanted;
    pic1(T_ARWING, x - 28, 27, a);
    for (i = 0; i < wanted; i++) pic1(i < rings ? T_RING : T_DOT, x + 20 * i, 26, a);
    pic1(T_PLANET, 568, 27, a);
    for (i = 0; i < 4; i++) {  /* nothing on this disc can raise them */
        pic1(T_COUNT + i, 410 + 50 * i, 395, a);
        text("0", 424 + 50 * i, 435, 1.f, 0xFFFFFF00 | a, -1);
    }
    FN(0x80121A20, void, void)();
}
void hookHud(void *a, void *b, void *c) {
    int alpha = (int)G(f32, 0x803C7380);
    setup();
    st.frames++;
    if (alpha > 255) alpha = 255;
    FN(0x8011F570, void, void *, void *, void *)(a, b, c);
    if (landing() || G(u8, 0x803C72CE)) return;
    if ((ASSETS->options & O_HUD) && alpha > 0) status(alpha, alpha - 6 * G(s16, 0x803C63B4));
    if ((ASSETS->options & O_WINDOW) && G(u16, 0x803C5430) != 0xFFFF && G(s16, 0x803C7410)) {
        u8 *w = FN(0x80016B28, u8 *, u32)(0x7C);
        int k = G(s16, 0x803C7410);
        if (k > 255) k = 255;
        window(*(s16 *)(w + 0x14) - 20, *(s16 *)(w + 0x16) - 16, *(u16 *)(w + 2) + 40, *(u16 *)(w + 10) + 32, k, 200);
    }
#ifdef DEBUG
    debug();
#endif
    if (st.paused) {
        window(150, 190, 340, 84, 255, 200);
        textMid(ASSETS->str[S_PAUSED], 320, 204, 1.f, 0xFFFFFFFF);
        textMid(ASSETS->str[S_QUIT], 320, 240, 1.f, 0xFFFFFFFF);
    }
}

#ifdef DEBUG
static void show(int v, f32 x, f32 y) {
    char buffer[12];
    if (v < 0) { text("-", x - 8, y, 1.f, 0xFFFF00FF, -1); v = -v; }
    text(number(buffer + 10, v, 6), x, y, 1.f, 0xFFFF00FF, -1);
}
static void debug(void) {
    u8 *p = objGetPlayer();
    if (!p) return;
    show(FN(((u32 *)*(u32 *)G(u32, 0x803C6580))[4], int, void)(), 120, 200); show(G(u8, 0x803C72D0), 220, 200);
    show(*(u16 *)(p + 0xB0), 320, 200); show(G(s16, 0x803C69B0), 420, 200);
    show((int)*(f32 *)(p + 0x0C), 120, 220); show((int)*(f32 *)(p + 0x10), 220, 220); show((int)*(f32 *)(p + 0x14), 320, 220);
    show(st.frames, 120, 240); show(*(s16 *)(p + 0xB4), 220, 240);
}
#endif
/* once a frame, before the menus of the shipped display: START leads back to the mission menu */
void hookControl(void) {
    if ((ASSETS->options & O_MENU) && st.mission >= 0 && objGetPlayer()) {
        u32 pressed = padGetPressed(0);
        if (st.paused) {
            padDisableButtons(0, 0xFFFF);
            if (pressed & 0x1200) { st.paused = 0; timeStop(0); }
            else if (pressed & 0x100) {
                timeStop(0);
                folderLoad(mapGetFolder(41), 0x10000000);
                toMenu();
            }
        } else if (pressed & 0x1000) {
            padDisableButtons(0, 0x1000);
            st.paused = 1; timeStop(1);
        }
    }
    FN(0x80125EA4, void, void)();
}

void *const table[] __attribute__((section(".head"), used)) = {
    (void *)0x53573031, hookBoot, hookStart, hookMenu, hookPlace, hookHud, hookControl, hookFlight, hookStaff };
