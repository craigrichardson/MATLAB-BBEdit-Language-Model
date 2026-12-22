// Emit byte offsets for all non-overlapping matches or a named capture.
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 4 && argc != 5) return 2;
    int error;
    PCRE2_SIZE offset;
    pcre2_code *regex = pcre2_compile((PCRE2_SPTR)argv[1], PCRE2_ZERO_TERMINATED,
                                      PCRE2_UTF, &error, &offset, NULL);
    if (!regex) {
        PCRE2_UCHAR reason[256];
        pcre2_get_error_message(error, reason, sizeof reason);
        fprintf(stderr, "PCRE2 offset %zu: %s\n", offset, reason);
        return 1;
    }
    int group = argc == 5 ? pcre2_substring_number_from_name(regex, (PCRE2_SPTR)argv[4]) : 0;
    if (group < 0) {
        fprintf(stderr, "Unknown capture %s\n", argv[3]);
        pcre2_code_free(regex);
        return 1;
    }
    pcre2_match_data *data = pcre2_match_data_create_from_pattern(regex, NULL);
    if (!data) return 1;
    PCRE2_SIZE length = strlen(argv[2]);
    int status = 0;
    offset = strtoull(argv[3], NULL, 10);
    while (offset <= length) {
        int rc = pcre2_match(regex, (PCRE2_SPTR)argv[2], length, offset, 0, data, NULL);
        if (rc == PCRE2_ERROR_NOMATCH) break;
        PCRE2_SIZE *v = pcre2_get_ovector_pointer(data);
        if (rc <= group || v[1] <= v[0] || v[2*group] == PCRE2_UNSET) {
            fprintf(stderr, "Invalid match at offset %zu (result %d)\n", offset, rc);
            status = 1;
            break;
        }
        printf("%zu %zu\n", v[2*group], v[2*group+1]);
        offset = v[1];
    }
    pcre2_match_data_free(data);
    pcre2_code_free(regex);
    return status;
}
