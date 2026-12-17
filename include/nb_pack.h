#ifndef NB_PACK_H
#define NB_PACK_H
#include <stddef.h>
#include <stdint.h>
/* Strict NPAK v2 subset; no heap allocation. 1 = valid, 0 = invalid/not found.
 * The caller owns the archive memory for the lifetime of returned views. */
int nb_pack_validate(const uint8_t *blob, size_t len);
int nb_pack_find(const uint8_t *blob, size_t len, const char *name,
                 const uint8_t **data, size_t *size);
#endif
