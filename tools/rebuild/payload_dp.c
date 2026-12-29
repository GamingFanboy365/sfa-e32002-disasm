/* Code that dinosaurplanet.py adds to the shipped main.dol. Freestanding C, linked at 0x803E4000.
 * It shows the title and the choice of the two heroes in front of the running game, then starts the chosen one.
 * Built like payload_2001.c, with payload_2001.ld; texInit and quad are the same as there. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;
typedef unsigned int u32; typedef int s32; typedef float f32;
#define G(type, address) (*(volatile type *)(address))
#define FN(address, ret, ...) ((ret(*)(__VA_ARGS__))(address))
typedef struct { u32 magic; s32 heroes; s32 start[2][3]; s32 message; void *tex[7]; } Assets;  /* start: map, point, player */
#define ASSETS ((Assets *)0x803E6000)
enum { T_TITLE, T_SABRE, T_KRYSTAL };          /* the numbers of the two cards in SCREENS.bin are 0 and 1 */
enum { TITLE, SELECT, CARD, PLAY };
#define padGetPressed FN(0x800147CC, u32, u32)
#define padDisableButtons FN(0x80014520, void, u32, u32)
#define objGetPlayer FN(0x8002D810, void *, void)
#define mainStartMap FN(0x80022154, void, s32, s32, s32, s32)
#define timeStop FN(0x80021FF8, void, s32)
static struct { s32 ready, state, timer, hero, stick, frames; } st = { 0, TITLE, 0, 1, 0, 0 };

static void texInit(u8 *t) {
    FN(0x80258608, void, void *, void *, u16, u16, u32, u32, u32, u32)
    (t + 0x20, t + 0x60, *(u16 *)(t + 10), *(u16 *)(t + 12), t[0x16], t[0x17], t[0x18], 0);
    FN(0x8025887C, void, void *, u32, u32, u32, u32, u32, f32, f32, f32)(t + 0x20, 1, 1, 0, 0, 0, 0.f, 0.f, 0.f);
    FN(0x80258A10, void, void *, void *)(t + 0x20, t);
    *(u32 *)(t + 0x40) = 0; t[0x48] = 0;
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

static void box(int alpha) { quad(0, 0, 0, 640, 480, 0, 0, 0, 0, alpha & 255, 0); }
static void centred(int n, f32 y, f32 scale, int light, int alpha) {
    void *t = ASSETS->tex[n];
    f32 w, h;
    if (!t) return;
    w = *(u16 *)((u8 *)t + 10); h = *(u16 *)((u8 *)t + 12);
    quad(t, 320 - w * scale * .5f, y - h * scale * .5f, w * scale, h * scale, 0, 0, w, h,
         (u32)light << 24 | light << 16 | light << 8 | (alpha & 255), 0);
}
static void start(int hero) {
    const s32 *s = ASSETS->start[hero];
    mainStartMap(s[0], s[1], s[2], -1);
}
/* in place of mainStartMap, when the front end starts */
void hookBoot(void) { st.state = TITLE; st.timer = 0; start(1); }

/* once a frame, before the menus of the shipped display */
void hookControl(void) {
    if (st.state != PLAY) {
        u32 pressed = padGetPressed(0);
        int y = FN(0x80014624, s8, u32)(0), move = y > 40 || y < -40;
        padDisableButtons(0, 0xFFFF);
        st.timer++;
        if (st.state == TITLE && st.timer > 30 && pressed & 0x1100) { st.state = SELECT; st.timer = 0; }
        else if (st.state == SELECT) {
            if (ASSETS->heroes > 1 && ((move && !st.stick) || pressed & 0xC)) st.hero ^= 1;
            if (pressed & 0x200) { st.state = TITLE; st.timer = 0; }
            else if (st.timer > 10 && pressed & 0x1100) {
                st.state = CARD; st.timer = 0;
                timeStop(0);
                start(st.hero);
            }
        }
        else if (st.state == CARD && st.timer > 150) { st.state = PLAY; timeStop(0); }
        st.stick = move;
        if (st.state < CARD && objGetPlayer()) timeStop(1);
    }
    FN(0x80125EA4, void, void)();
}
void hookHud(void *a, void *b, void *c) {
    if (!st.ready) {
        int i;
        st.ready = 1;
        for (i = 0; i < 7; i++) if (ASSETS->tex[i]) texInit(ASSETS->tex[i]);
    }
    if (st.state != PLAY) G(f32, 0x803C7380) = 0;      /* the display of the shipped game is invisible */
    FN(0x8011F570, void, void *, void *, void *)(a, b, c);
    st.frames++;
    if (st.state == TITLE) { box(255); centred(T_TITLE, 240, 1, 255, st.timer * 8 > 255 ? 255 : st.timer * 8); }
    else if (st.state == SELECT) {
        box(255);
        centred(T_KRYSTAL, ASSETS->heroes > 1 ? 190 : 240, 1.6f, st.hero ? 255 : 90, 255);
        if (ASSETS->heroes > 1) centred(T_SABRE, 290, 1.6f, st.hero ? 90 : 255, 255);
    } else if (st.state == CARD) {
        int left = (150 - st.timer) * 8;
        if (left > 255) left = 255;
        box(left);
        centred(st.hero ? T_KRYSTAL : T_SABRE, 231, 2, 255, left);
    } else if (ASSETS->message) FN(0x80015FF4, void, s32)(ASSETS->message);
}
void *const table[] __attribute__((section(".head"), used)) = { (void *)0x44503030, hookBoot, hookHud, hookControl };
