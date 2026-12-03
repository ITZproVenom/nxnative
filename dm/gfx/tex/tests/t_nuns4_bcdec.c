/* Standalone legacy decoder smoke test; no Metal or game files required. */
#include "../nvn_bcdec.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    uint32_t pf = 0;
    int bpp = 0;
    for (uint32_t f = 0x41; f <= 0x50; ++f)
        assert(nvn_bc_unpacked(f, &pf, &bpp) && bpp > 0);
    assert(!nvn_bc_unpacked(0, &pf, &bpp));
    const uint8_t red_bc1[8] = {0x00, 0xf8, 0, 0, 0, 0, 0, 0};
    uint8_t pixels[3 * 16];
    memset(pixels, 0xa5, sizeof pixels);
    assert(nvn_bc_decode(0x42, red_bc1, 8, 3, 3, pixels, 16) == 0);
    for (int y = 0; y < 3; ++y) {
        for (int x = 0; x < 3; ++x) {
            const uint8_t *p = pixels + y * 16 + x * 4;
            assert(p[0] == 255 && p[1] == 0 && p[2] == 0 && p[3] == 255);
        }
        for (int x = 12; x < 16; ++x) assert(pixels[y * 16 + x] == 0xa5);
    }
    puts("NUNS4 BC decoder smoke test passed");
    return 0;
}
