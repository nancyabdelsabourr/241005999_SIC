BASIC   START   1000
        LDA     NUM1
        SUB     NUM2
        STA     ANS
        RSUB
NUM1    WORD    25
NUM2    WORD    10
ANS     RESW    1
        END     BASIC
