COPY    START   1000
FIRST   LDA     ALPHA
        ADD     BETA
        STA     GAMMA
        RSUB
ALPHA   WORD    5
BETA    WORD    10
GAMMA   RESW    1
        END     FIRST
