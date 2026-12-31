srl $t0,$a0,8
addiu $t0,$t0,-160
sltiu $t0,$t0,59
beq $t0,$zero,bios
addu $t0,$s1,$zero
lui $t6,0x8009
addiu $t6,$t6,-128
addu $t1,$zero,$zero
addu $t4,$t6,$zero
addiu $t5,$t6,32
# Only for proportional tiles. The caller saves/restores s3 and uses
# it at 8006BB8C to add a second foreground pixel to every stroke.
subu $s3,$zero,$s3
clear:
addiu $t4,$t4,4
bne $t4,$t5,clear
sw $zero,-4($t4)
back:
lbu $t2,0($t0)
nop
addiu $t3,$t2,-192
sltiu $t3,$t3,27
bne $t3,$zero,start
addiu $t2,$t2,-160
sltiu $t3,$t2,27
beq $t3,$zero,done
slti $t3,$t1,-512
bne $t3,$zero,done
addiu $t0,$t0,-2
b back
addiu $t1,$t1,-16
next:
lbu $t2,0($t0)
nop
addiu $t2,$t2,-160
sltiu $t3,$t2,27
beq $t3,$zero,done
nop
start:
andi $t2,$t2,31
lbu $t3,1($t0)
sll $t4,$t2,1
addu $t2,$t2,$t4
sltiu $t5,$t3,241
bne $t5,$zero,regular
nop
addiu $t3,$t3,-231
regular:
addiu $t3,$t3,-1
decode:
sltiu $t4,$t3,80
bne $t4,$zero,glyph
nop
addiu $t2,$t2,1
b decode
addiu $t3,$t3,-80
glyph:
lui $t4,0x8009
addiu $t4,$t4,-2528
sll $t5,$t2,1
addu $t2,$t2,$t5
sll $t2,$t2,2
addu $t4,$t4,$t2
lbu $a1,0($t4)
slti $t5,$t1,-7
bne $t5,$zero,advance
nop
addiu $t5,$t4,11
addiu $t7,$t6,4
addiu $t9,$t1,8
row:
lbu $t8,1($t4)
lbu $a2,0($t7)
sll $t8,$t8,16
srlv $t8,$t8,$t9
lbu $a3,1($t7)
srl $a0,$t8,8
or $a3,$a3,$t8
or $a2,$a2,$a0
sb $a3,1($t7)
sb $a2,0($t7)
addiu $t4,$t4,1
bne $t4,$t5,row
addiu $t7,$t7,2
advance:
addu $t1,$t1,$a1
slti $t2,$t1,16
beq $t2,$zero,done
addu $t2,$t3,$zero
bgez $t3,glyph
addiu $t3,$zero,-1
b next
addiu $t0,$t0,2
done:
jr $ra
addu $v0,$t6,$zero
bios:
j 0x8004f770
nop


# Full-width KROM requests from SCENE, MEMORY and the save dialog.
# Each record holds the SJIS key and 11 indices into a halfword pool.
scene_entry:
# Only SCENE.OVR +7bf8 has the caller's saved word advance at sp+1c.
b common
addiu $t7,$zero,1
fixed:
addu $t7,$zero,$zero
common:
andi $t0,$a0,65535
lui $t1,0x8009
addiu $t1,$t1,FIXED_TABLE
addiu $t2,$zero,79
lookup:
lhu $t3,0($t1)
addiu $t2,$t2,-1
beq $t0,$t3,found
addiu $t1,$t1,14
bne $t2,$zero,lookup
nop
addiu $t2,$zero,176
jr $t2
addiu $t1,$zero,81
found:
lbu $t5,-1($t1)
beq $t7,$zero,ordinary
lui $v0,0x8009
sw $t5,28($sp)
ordinary:
addiu $v0,$v0,-128
sw $zero,0($v0)
sw $zero,24($v0)
sw $zero,28($v0)
addiu $t2,$v0,4
addiu $t3,$v0,26
lui $t4,0x8009
addiu $t4,$t4,ROW_POOL
fixed_row:
lbu $t5,-12($t1)
addiu $t1,$t1,1
sll $t5,$t5,1
addu $t5,$t4,$t5
lhu $t5,0($t5)
addiu $t2,$t2,2
bne $t2,$t3,fixed_row
sh $t5,-2($t2)
jr $ra
nop

# The original caller sets s3 to 1 for card text. Negative marks
# proportional bold requests. Preserve the original shadow otherwise.
shadow:
bgez $s3,shadow_return
srl $t7,$v1,1
addu $t7,$zero,$zero
shadow_return:
j 0x8006bb50
nop
