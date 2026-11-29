STRTEST START   4000
        CLEAR   X
COPYCH  LDCH    MSG,X
        STCH    DEST,X
        TIX     SIZE
        JLT     COPYCH
        RSUB
MSG     BYTE    C'SIC'
HEXVAL  BYTE    X'0A1B'
SIZE    WORD    3
DEST    RESB    3
        END     STRTEST
