; calc.asm — NASM (Linux, x86-64)
; Обчислення: b - c + a
; Друкує: "Result = <число>"

section .data
    msg     db "Result = ", 0
    msglen  equ $ - msg

    a       dq 5
    b       dq 8
    c       dq 3

    nl      db 10

section .bss
    buf     resb 32

section .text
    global _start

_start:
    mov     rax, [b]
    sub     rax, [c]
    add     rax, [a]

    mov     rdi, rax
    call    u64_to_dec

    mov     r8, rsi
    mov     r9, rdx

    mov     rax, 1
    mov     rdi, 1
    mov     rsi, msg
    mov     rdx, msglen
    syscall

    mov     rax, 1
    mov     rdi, 1
    mov     rsi, r8
    mov     rdx, r9
    syscall

    mov     rax, 1
    mov     rdi, 1
    mov     rsi, nl
    mov     rdx, 1
    syscall

    mov     rax, 60
    xor     rdi, rdi
    syscall

u64_to_dec:
    push    rbx
    push    r12
    push    r13

    mov     rax, rdi
    mov     r12, 0

    test    rax, rax
    jns     .pos
    neg     rax
    mov     r12, 1
.pos:
    mov     rbx, 10
    lea     rsi, [buf + 32]
    mov     r13, 0

.loop:
    xor     rdx, rdx
    div     rbx
    add     dl, '0'
    dec     rsi
    mov     [rsi], dl
    inc     r13
    test    rax, rax
    jnz     .loop

    cmp     r12, 0
    je      .done
    dec     rsi
    mov     byte [rsi], '-'
    inc     r13
.done:
    mov     rdx, r13
    pop     r13
    pop     r12
    pop     rbx
    ret