LOOPEX  START   2000
        CLEAR   X
LOOP    LDCH    STR,X
        STCH    OUT,X
        TIX     LEN
        JLT     LOOP
        RSUB
STR     BYTE    C'HELLO'
OUT     RESB    5
LEN     WORD    5
        END     LOOPEX
