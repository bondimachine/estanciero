; SHOT.COM - TSR: cada N ticks vuelca VGA modo 12h (4 planos) + DAC a SHOTnn.RAW
org 100h
start: jmp install
old1c   dd 0
cnt     dw 0
num     db 0
numw    dw 0
busy    db 0
indos   dd 0
fname   db 'SHOT000.RAW',0
oldss   dw 0
oldsp   dw 0
saveg4  db 0
saveg5  db 0
INTERVAL equ 2
keyptr  dw keybuf
keyend  dw keybuf
keytick dw 0
keybrk  db 0
old33   dd 0
m33cnt: times 64 db 0
mact    db 0
mx      dw 0
my      dw 0
mb      dw 0
mptr    dw mbuf
mend    dw mbuf
mtick   dw 0
h33:
    cmp ax,3
    jne .cnt
    cmp byte [cs:mact],0
    je .cnt
    mov bx,[cs:mb]
    mov cx,[cs:mx]
    mov dx,[cs:my]
    iret
.cnt:
    cmp ax,64
    jae .chain
    push bx
    mov bx,ax
    cmp byte [cs:m33cnt+bx],255
    je .sat
    inc byte [cs:m33cnt+bx]
.sat:
    pop bx
.chain:
    jmp far [cs:old33]
handler:
    pushf
    call far [cs:old1c]
    call keys
    call mouse
    cmp byte [cs:busy],0
    jne .out
    inc word [cs:cnt]
    cmp word [cs:cnt],INTERVAL
    jb .out
    push es
    push bx
    les bx,[cs:indos]
    cmp byte [es:bx],0
    pop bx
    pop es
    jne .out
    mov word [cs:cnt],0
    mov byte [cs:busy],1
    mov [cs:oldss],ss
    mov [cs:oldsp],sp
    cli
    mov ax,cs
    mov ss,ax
    mov sp,stacktop
    sti
    push ax
    push bx
    push cx
    push dx
    push si
    push di
    push ds
    push es
    call dump
    pop es
    pop ds
    pop di
    pop si
    pop dx
    pop cx
    pop bx
    pop ax
    cli
    mov ss,[cs:oldss]
    mov sp,[cs:oldsp]
    sti
    mov byte [cs:busy],0
.out:
    iret
kbwait:
    push cx
    mov cx,0ffffh
.w: in al,64h
    test al,2
    jz .ok
    loop .w
.ok: pop cx
    ret
kbsend:             ; al = scancode
    push ax
    call kbwait
    mov al,0d2h
    out 64h,al
    call kbwait
    pop ax
    out 60h,al
    ret
mouse:
    push ax
    push si
    mov si,[cs:mptr]
    cmp si,[cs:mend]
    jae .mdone
    inc word [cs:mtick]
    mov ax,[cs:mtick]
    cmp ax,[cs:si]
    jb .mdone
    mov word [cs:mtick],0
    mov ax,[cs:si+2]
    mov [cs:mx],ax
    mov ax,[cs:si+4]
    mov [cs:my],ax
    mov al,[cs:si+6]
    xor ah,ah
    mov [cs:mb],ax
    mov byte [cs:mact],1
    add word [cs:mptr],7
.mdone:
    pop si
    pop ax
    ret
keys:
    push ax
    push si
    cmp byte [cs:keybrk],0
    je .nobrk
    mov al,[cs:keybrk]
    or al,80h
    mov byte [cs:keybrk],0
    call kbsend
    jmp .done
.nobrk:
    mov si,[cs:keyptr]
    cmp si,[cs:keyend]
    jae .done
    inc word [cs:keytick]
    mov ax,[cs:si]
    and ax,7fffh
    cmp [cs:keytick],ax
    jb .done
    mov word [cs:keytick],0
    mov al,[cs:si+2]
    test byte [cs:si+1],80h
    jnz .raw
    mov [cs:keybrk],al
.raw:
    add word [cs:keyptr],3
    call kbsend
.done:
    pop si
    pop ax
    ret
dump:
    push cs
    pop ds
    cmp word [numw],999
    jae .ret
    mov ax,[numw]
    mov bl,100
    div bl
    add al,30h
    mov [fname+4],al
    mov al,ah
    xor ah,ah
    mov bl,10
    div bl
    add ax,3030h
    mov [fname+5],al
    mov [fname+6],ah
    inc word [numw]
    mov ah,3ch
    xor cx,cx
    mov dx,fname
    int 21h
    jc .ret
    mov bx,ax
    ; guardar GC idx4/5
    mov dx,3ceh
    in al,dx
    push ax
    mov al,4
    out dx,al
    inc dx
    in al,dx
    mov [saveg4],al
    dec dx
    mov si,0
.plane:
    mov dx,3ceh
    mov al,4
    out dx,al
    inc dx
    mov ax,si
    out dx,al
    ; copiar 38400 bytes A000:0 -> archivo en bloques via buffer
    push ds
    mov ax,0a000h
    mov ds,ax
    mov ah,40h
    mov cx,32768
    xor dx,dx
    int 21h
    mov ah,40h
    mov cx,32768
    mov dx,32768
    int 21h
    pop ds
    inc si
    cmp si,4
    jb .plane
    mov dx,3ceh
    mov al,4
    out dx,al
    inc dx
    mov al,[saveg4]
    out dx,al
    dec dx
    pop ax
    out dx,al
    ; DAC 256*3
    mov dx,3c7h
    mov al,0
    out dx,al
    mov dx,3c9h
    mov di,dacbuf
    mov cx,768
.dac:
    in al,dx
    mov [di],al
    inc di
    loop .dac
    ; attribute palette 16 regs
    mov di,acbuf
    mov cl,0
.ac:
    mov dx,3dah
    in al,dx
    mov dx,3c0h
    mov al,cl
    out dx,al
    inc dx
    in al,dx
    mov [di],al
    inc di
    dec dx
    inc cl
    cmp cl,16
    jb .ac
    mov dx,3dah
    in al,dx
    mov dx,3c0h
    mov al,20h
    out dx,al
    mov dx,3d4h
    mov al,0ch
    out dx,al
    inc dx
    in al,dx
    mov [crtc],al
    dec dx
    mov al,0dh
    out dx,al
    inc dx
    in al,dx
    mov [crtc+1],al
    mov ah,40h
    mov cx,768+16+2
    mov dx,dacbuf
    int 21h
    mov ah,40h
    mov cx,64
    mov dx,m33cnt
    int 21h
    mov ah,3eh
    int 21h
.ret:
    ret
dacbuf: times 768 db 0
acbuf:  times 16 db 0
crtc:   db 0,0
        times 512 db 0
stacktop:
keyfile db 'KEYS.BIN',0
keybuf: times 600 db 0
mfile   db 'MOUSE.BIN',0
mbuf:   times 1400 db 0
install:
    mov ax,3d00h
    mov dx,mfile
    int 21h
    jc .nom
    mov bx,ax
    mov ah,3fh
    mov cx,1400
    mov dx,mbuf
    int 21h
    jc .mclose
    add ax,mbuf
    mov [mend],ax
.mclose:
    mov ah,3eh
    int 21h
.nom:
    mov ax,3d00h
    mov dx,keyfile
    int 21h
    jc .nokeys
    mov bx,ax
    mov ah,3fh
    mov cx,600
    mov dx,keybuf
    int 21h
    jc .close
    add ax,keybuf
    mov [keyend],ax
.close:
    mov ah,3eh
    int 21h
.nokeys:
    mov ah,34h
    int 21h
    mov [indos],bx
    mov [indos+2],es
    mov ax,351ch
    int 21h
    mov [old1c],bx
    mov [old1c+2],es
    mov ax,251ch
    mov dx,handler
    int 21h
    mov ax,3533h
    int 21h
    mov [old33],bx
    mov [old33+2],es
    mov ax,2533h
    mov dx,h33
    int 21h
    mov dx,mbuf+1400
    add dx,15
    mov cl,4
    shr dx,cl
    mov ax,3100h
    int 21h
