MEMTEST START   3000
        LDA     VAL1
        STA     BUF1
        RESB    40
        LDA     VAL2
        STA     BUF2
VAL1    BYTE    X'F1'
VAL2    WORD    100
BUF1    RESW    2
BUF2    RESW    2
        END     MEMTEST
