#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 3 || (strcmp(argv[1], "1") && strcmp(argv[1], "2"))) {
        fprintf(stderr, "usage: day@DAY@ PART INPUT\n");
        return 2;
    }
    FILE *input = fopen(argv[2], "r");
    if (!input) {
        perror(argv[2]);
        return 1;
    }
    fclose(input);
    fprintf(stderr, "Write day @DAY@ part %s by hand\n", argv[1]);
    return 2;
}
