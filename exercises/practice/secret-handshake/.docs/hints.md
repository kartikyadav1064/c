
## C: who owns the returned array?

The reference allocates memory on the heap and returns it to the caller.
That memory stays valid after the function returns, and the caller must `free` it once.
String literals stored in such an array must not be freed.

Pitfall: `sizeof` can count the elements of a local array, but not of an allocated array reached through a pointer.

```c
#include <stdio.h>
#include <stdlib.h>

static const char **make_colors(void)
{
   const char **colors = calloc(3, sizeof *colors);
   if (colors)
      colors[0] = "red";
   return colors;
}

int main(void)
{
   const char *local[3] = {"red"};
   const char **colors = make_colors();
   if (!colors)
      return 1;
   printf("local array: %zu\n", sizeof local / sizeof local[0]);
   printf("returned pointer: %zu\n", sizeof colors / sizeof colors[0]);
   free(colors);
   return 0;
}
```

Expected output:

```text
local array: 3
returned pointer: 1
```

`local` is an array, so `sizeof` includes all three elements.
`colors` is only a pointer, so the division compares two pointer sizes.
It does not report the three allocated slots. The length must be known separately.

Reference: [C dynamic memory management](https://en.cppreference.com/w/c/memory)
