/* What the game was doing when it stopped, for a real GameCube. Freestanding C, linked at 0x803E9000, behind payload_2001.
 * Four lines are written into the finished pictures from the interrupt of the picture change, so that they go on when the game
 * itself hangs: after an error or 10 seconds without a new picture, with --with hwtest always. See docs/hardware.md.
 * clang --target=powerpc-unknown-eabi -mcpu=750 -Os -ffreestanding -fno-builtin -fno-pic -fno-zero-initialized-in-bss \
 *       -fno-jump-tables -c hwtest.c -o h.o
 * ld.lld -T hwtest.ld h.o -o h.elf && llvm-objcopy -O binary h.elf hwtest.bin */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define G(type, address) (*(volatile type *)(address))
#define FN(address, ret, ...) ((ret(*)(__VA_ARGS__))(address))
#define print FN(0x80132E00, void, u32, u32, const char *, ...)  /* text of the crash screen, into the picture at 0x803C7564 */
#define RAM(p) ((u32)(p) >= 0x80003000 && (u32)(p) < 0x81800000 && !((u32)(p) & 3))
enum { TOP = 384, HEIGHT = 58 };
static volatile u32 always = 0x48575431;  /* "HWT1": the builder puts 0 or 1 here */

static struct { void (*before)(u32); u32 count, flips, shown, disc, reads, still, idle, error[4], context[0x1A0 / 4]; } st = { 0 };

static void lines(u32 picture) {
    u32 *context = (u32 *)0x80397488, *stack, back[5], i, error = st.error[3];  /* the main thread */
    u32 *strip = (u32 *)(picture + TOP * 1280);
    if (error) context = st.context;
    for (i = 0; i < HEIGHT * 320; i++) strip[i] = 0x10801080;
    for (i = 0, stack = (u32 *)context[1]; i < 5; i++) {
        back[i] = 0;
        if (!RAM(stack)) continue;
        stack = (u32 *)*stack;
        if (RAM(stack)) back[i] = stack[1];
    }
    G(u32, 0x803C7564) = picture;
    print(24, TOP + 4, "T%d F%d D%d N%d W%d", st.count, st.flips, G(u32, 0x803C7B50) ? G(u32, G(u32, 0x803C7B50) + 12) : 0,
          st.reads, st.still / 60);
    print(24, TOP + 17, "P%08X L%08X G%04X", context[0x198 / 4], context[0x84 / 4], G(u16, 0xCC000000));
    print(24, TOP + 30, "%08X %08X %08X", back[1], back[2], back[3]);
    if (error) print(24, TOP + 43, "ERROR%d A%08X S%08X", st.error[0], st.error[1], st.error[2]);
    else print(24, TOP + 43, "%08X R%04X%04X Q%04X%04X", back[4], G(u16, 0xCC00003A), G(u16, 0xCC000038), G(u16, 0xCC000032),
               G(u16, 0xCC000030));
    FN(0x8023FF50, void, void *, u32)(strip, HEIGHT * 1280);  /* out of the cache, into the memory the screen is read from */
}

static void retrace(u32 count) {
    u32 keep = G(u32, 0x803C7564), a = G(u32, 0x803C67F4), b = G(u32, 0x803C67F8), shown = G(u32, 0xCC00201C), block, at;
    if (st.before) st.before(count);
    st.count++;
    if (shown != st.shown) { st.shown = shown; st.flips++; st.idle = 0; } else st.idle++;
    block = G(u32, 0x803C7B50);
    at = RAM(block) ? G(u32, block + 0x10) + G(u32, block + 0x20) : 0;  /* place of the read, and how much of it has come */
    if (at != st.disc) { st.disc = at; st.reads++; st.still = 0; } else st.still++;
    if (!st.error[3] && RAM(G(u32, 0x803C7570))) {  /* keep the data of the first error */
        u32 i, *context = (u32 *)G(u32, 0x803C7570);
        st.error[0] = G(u16, 0x803C7574); st.error[1] = G(u32, 0x803C7568); st.error[2] = G(u32, 0x803C756C); st.error[3] = 1;
        for (i = 0; i < 0x1A0 / 4; i++) st.context[i] = context[i];
    }
    if (!always && !st.error[3] && (st.idle < 600 || st.still < 300)) return;  /* all is well, or it is still loading */
    if (RAM(a)) lines(a);
    if (RAM(b)) lines(b);
    G(u32, 0x803C7564) = keep;
}

/* in place of VISetPostRetraceCallback, when the game prepares its pictures */
__attribute__((section(".text.0"), used)) void *hookRetrace(void (*callback)(u32)) {
    st.before = callback;
    FN(0x80240F28, void *, u32, void *)(6, (void *)0x801332A8);  /* a wrong instruction: the game leaves this one out */
    return FN(0x8024A698, void *, void *)((void *)retrace);
}
