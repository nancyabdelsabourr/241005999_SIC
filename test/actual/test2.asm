ARRTEST START   2000
        LDX     ZERO
NEXT    LDA     LIST,X
        ADD     ONE
        STA     LIST,X
        TIX     MAX
        JLT     NEXT
        RSUB
ZERO    WORD    0
ONE     WORD    1
MAX     WORD    9
LIST    WORD    10
        WORD    20
        WORD    30
        END     ARRTEST
