#include <CommonCrypto/CommonDigest.h>
#include <stdint.h>
#include <string.h>

// macOS little-endian. Return offset or count if no share was found.
uint32_t scan(const unsigned char *header, uint32_t start, uint32_t count,
              const unsigned char *target, unsigned char *best) {
    CC_SHA256_CTX base, ctx;
    unsigned char hash[32], tmp[32];
    CC_SHA256_Init(&base);
    CC_SHA256_Update(&base, header, 76);
    for (uint32_t i=0; i<count; i++) {
        uint32_t nonce=start+i;
        ctx=base;
        CC_SHA256_Update(&ctx,&nonce,4);
        CC_SHA256_Final(tmp,&ctx);
        CC_SHA256(tmp,32,hash);
        for (int k=31;k>=0;k--) {
            if(hash[k]>best[k]) break;
            if(hash[k]<best[k]) { memcpy(best,hash,32); break; }
        }
        for (int k=31;k>=0;k--) {
            if (hash[k]<target[k]) return i;
            if (hash[k]>target[k]) break;
            if (!k) return i;
        }
    }
    return count;
}
