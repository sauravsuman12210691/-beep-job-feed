Experience ranges used the last number, so eligible posts like “0-2 yrs” were excluded.
City aliases and duplicate keys were case-sensitive.
I use the lowest experience number and normalize city aliases and duplicate keys.
I added case-insensitive city and title search and a JSON endpoint sorted newest first.
I dropped the old maximum-years behavior and kept the API dependency-free.
The original tests and dataset are unchanged.
