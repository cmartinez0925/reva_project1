#!/usr/bin/env python3
import argparse


GLOBAL_OPCODE_MAP = {
    # OPCODE : [ mnemonic or None if requires opcode extension, hasModRMByte,
    # OpEn, OpcodeExtension dictionary]

    # ADD
    0x05: ['add eax,', False, 'id', None],  # id: EAX and imm32
    0x01: ['add', True, 'mr', None],  # mr: ModRM reg/memory, register
    0x03: ['add', True, 'rm', None],  # rm: ModRM register, reg/memory

    # AND
    0x25: ['and eax,', False, 'id', None],  # id: EAX and imm32
    0x21: ['and', True, 'mr', None],  # mr: ModRM reg/memory, register
    0x23: ['and', True, 'rm', None],  # rm: ModRM register, reg/memory

    # CALL
    0xE8: ['call offset_', False, 'id', None],  # d: Call near, relative offset

    # CLFLUSH
    0x0F: [None, True, 'm', {7: 'clflush'}],  # m: ModRM memory 0x0FAE

    # CMP
    0x3D: ['cmp eax,', False, 'id', None],  # i: EAX and imm32
    0x39: ['cmp', True, 'mr', None],  # mr: ModRM reg/memory, register
    0x3B: ['cmp', True, 'rm', None],  # rm: ModRM register, reg/memory

    # DEC (decrement register)
    0x48: ['dec eax', False, 'o', None],  # o: One-byte opcode, register only
    0x49: ['dec ecx', False, 'o', None],  # o: One-byte opcode, register only
    0x4A: ['dec edx', False, 'o', None],  # o: One-byte opcode, register only
    0x4B: ['dec ebx', False, 'o', None],  # o: One-byte opcode, register only
    0x4C: ['dec esp', False, 'o', None],  # o: One-byte opcode, register only
    0x4D: ['dec ebp', False, 'o', None],  # o: One-byte opcode, register only
    0x4E: ['dec esi', False, 'o', None],  # o: One-byte opcode, register only
    0x4F: ['dec edi', False, 'o', None],  # o: One-byte opcode, register only

    # INC (increment register)
    0x40: ['inc eax', False, 'o', None],  # o: One-byte opcode, register only
    0x41: ['inc ecx', False, 'o', None],  # o: One-byte opcode, register only
    0x42: ['inc edx', False, 'o', None],  # o: One-byte opcode, register only
    0x43: ['inc ebx', False, 'o', None],  # o: One-byte opcode, register only
    0x44: ['inc esp', False, 'o', None],  # o: One-byte opcode, register only
    0x45: ['inc ebp', False, 'o', None],  # o: One-byte opcode, register only
    0x46: ['inc esi', False, 'o', None],  # o: One-byte opcode, register only
    0x47: ['inc edi', False, 'o', None],  # o: One-byte opcode, register only

    # JMP
    0xE9: ['jmp offset_', False, 'id', None],  # d: Jump near, relative offset
    0xEB: ['jmp offset_', False, 'ib', None],  # d: Jump short, relative offset

    # JZ/JNZ
    0x74: ['jz offset_', False, 'ib', None],  # d: Jump short, relative offset
    0x0F: ['jz offset_', False, 'id', None],  # d: Jump near, relative offset 0x0F84
    0x75: ['jnz offset_', False, 'ib', None],  # d: Jump short, relative offset
    0x0F: ['jnz offset_', False, 'id', None],  # d: Jump near, relative offset 0x0F85

    # LEA
    0x8D: ['lea', True, 'rm', None],  # rm: Load effective address to register

    # MOV
    0xA1: ['mov eax, ', False, 'fd', None],  # fd: Move moffs32 to EAX
    0xA3: ['mov', False, 'td', None],  # td: Move EAX to moffs32
    0xB8: ['mov eax,', False, 'oi', None],  # oi: Move immediate to eax
    0xB9: ['mov ecx,', False, 'oi', None],  # oi: Move immediate to ecx
    0xBA: ['mov edx,', False, 'oi', None],  # oi: Move immediate to edx
    0xBB: ['mov ebx,', False, 'oi', None],  # oi: Move immediate to ebx
    0xBC: ['mov esp,', False, 'oi', None],  # oi: Move immediate to esp
    0xBD: ['mov ebp,', False, 'oi', None],  # oi: Move immediate to ebp
    0xBE: ['mov esi,', False, 'oi', None],  # oi: Move immediate to esi
    0xBF: ['mov edi,', False, 'oi', None],  # oi: Move immediate to edi
    0xC7: ['mov', True, 'mi', None],  # mi: Move immediate to reg/mem
    0x89: ['mov', True, 'mr', None],  # mr: Move reg to reg/mem
    0x8B: ['mov', True, 'rm', None],  # rm: Move reg/mem to reg

    # MOVSD
    0xA5: ['movsd', False, 'zo', None],  # x: String operations with DS/ES segment

    # NOP
    0x90: ['nop', False, 'zo', None],  # No operands

    # OR
    0x0D: ['or eax,', False, 'id', None],  # i: OR imm32 to EAX
    0x09: ['or', True, 'mr', None],  # mr: OR reg to reg/mem
    0x0B: ['or', True, 'rm', None],  # rm: OR reg/mem to reg

    # POP
    0x8F: [None, True, 'm', {0: 'pop'}],  # m: Pop from stack into reg/memory
    0x58: ['pop eax', False, 'o', None],  # o: Pop from stack into register
    0x59: ['pop ecx', False, 'o', None],  # o: Pop from stack into register
    0x5A: ['pop edx', False, 'o', None],  # o: Pop from stack into register
    0x5B: ['pop ebx', False, 'o', None],  # o: Pop from stack into register
    0x5C: ['pop esp', False, 'o', None],  # o: Pop from stack into register
    0x5D: ['pop ebp', False, 'o', None],  # o: Pop from stack into register
    0x5E: ['pop esi', False, 'o', None],  # o: Pop from stack into register
    0x5F: ['pop edi', False, 'o', None],  # o: Pop from stack into register

    # PUSH
    0x50: ['push eax', False, 'o', None],  # o: Push register to stack
    0x51: ['push ecx', False, 'o', None],  # o: Push register to stack
    0x52: ['push edx', False, 'o', None],  # o: Push register to stack
    0x53: ['push ebx', False, 'o', None],  # o: Push register to stack
    0x54: ['push esp', False, 'o', None],  # o: Push register to stack
    0x55: ['push ebp', False, 'o', None],  # o: Push register to stack
    0x56: ['push esi', False, 'o', None],  # o: Push register to stack
    0x57: ['push edi', False, 'o', None],  # o: Push register to stack
    0x68: ['push', False, 'id', None],  # i: Push imm32 to stack
    0x6A: ['push', False, 'ib', None],  # i: Push imm8 to stack

    # REPNE CMPSD
    0xF2: ['repne cmpsd', False, 'zo', None],  # x: Compare string data 0xF2A7

    # RETF/RETN
    0xCB: ['retf', False, 'zo', None],  # Far return, no operands
    0xCA: ['retf ', False, 'iw', None],  # Far return with immediate
    0xC3: ['retn', False, 'zo', None],  # Near return, no operands
    0xC2: ['retn ', False, 'iw', None],  # Near return with immediate

    # SUB
    0x2D: ['sub eax,', False, 'id', None],  # i: Subtract imm32 from EAX
    0x29: ['sub', True, 'mr', None],  # mr: Subtract reg from reg/mem
    0x2B: ['sub', True, 'rm', None],  # rm: Subtract reg/mem from reg

    # TEST
    0xA9: ['test eax,', False, 'id', None],  # i: Test EAX with immediate
    0x85: ['test', True, 'mr', None],  # rm: Test reg with reg/mem

    # XOR
    0x35: ['xor eax,', False, 'id', None],  # i: XOR immediate with EAX
    0x31: ['xor', True, 'mr', None],  # mr: XOR reg with reg/mem
    0x33: ['xor', True, 'rm', None],  # rm: XOR reg/mem with reg

    # OPCODE Extensions
    0x81: [None, True, 'mi', {0: 'add', 1: 'or', 4: 'and', 5: 'sub', 6: 'xor', 7: 'cmp'}],
    0xFF: [None, True, 'm', {0: 'inc', 1: 'dec', 2: 'call offset_', 4: 'jmp offset_', 6: 'push'}], 
    0xF7: [None, True, 'mi', {0: 'test', 2: 'not', 7: 'idiv'}], 
}


GLOBAL_REGISTER_NAMES = [ 
    'eax', #000
    'ecx', #001
    'edx', #010
    'ebx', #011
    'esp', #100
    'ebp', #101
    'esi', #110
    'edi', #111
]

CL_FLUSH = 0x0F
JZ = 0x0F
JNZ = 0x0F
LEA = 0x8D
REPNE_CMPSD = 0xF2

def calculate_offset(orig_index, instruction_end_addr, imm):
    return orig_index + (instruction_end_addr - orig_index) + imm

def consume_next_bytes(binary, num_of_bytes, instruction_bytes, current_byte):
    for _ in range(num_of_bytes): #add disp32 to instruction
        instruction_bytes += f" {binary[current_byte]:02X}"
        current_byte += 1
    return instruction_bytes, current_byte

def convert_int_to_bytes(binary, current_byte, start, end):
    value = binary[current_byte + start:current_byte + end]

    if type(value) == bytes:
        return int.from_bytes(binary[current_byte + start:current_byte + end], byteorder='little', signed=True)
    return value

def convert_twos_complement(value, bit_width, offset=False):
    # Calculate the maximum value for the bit width (e.g., 32 bits -> 0xFFFFFFFF)
    mask = (1 << bit_width) - 1
    # Convert the number into its two's complement form
    twos_complement_value = value & mask
    if offset:
        return (f"0x{twos_complement_value:0{bit_width//4}X}", f"{twos_complement_value:08X}")
    # Return the hex value as a string
    return f"0x{twos_complement_value:0{bit_width//4}X}"

def handle_sib(binary, current_byte, instruction_bytes):
    sib = binary[current_byte]
    instruction_bytes += f" {binary[current_byte]:02x}"
    scale, index, base = parseSIB(sib)
    current_byte += 1
    return scale, index, base, current_byte, instruction_bytes

def isValidOpcode(opcode):
    return opcode in GLOBAL_OPCODE_MAP.keys()

def parseMODRM(modrm):
    mod = (modrm & 0b11000000) >> 6
    reg = (modrm & 0b00111000) >> 3
    rm  = (modrm & 0b00000111)
    return (mod, reg, rm)

def parseSIB(sib):
    scale = (sib & 0b11000000) >> 6
    index = (sib & 0b00111000) >> 3
    base  = (sib & 0b00000111)
    return (scale, index, base)

def printDisasm(output_list, offsetList):
    for addr in sorted(output_list):
        if addr in offsetList:
            print(f"offset_0x{addr}:")
        print(f"{addr}: {output_list[addr]}")

def disassemble(binary):
    try:
        outputList = {}
        offsetList = []
        current_byte = 0

        while current_byte < len(binary):
            implemented = False
            opcode = binary[current_byte]	#current byte to work on
            instruction_bytes = f"{binary[current_byte]:02x}"
            instruction = ''
            orig_index = current_byte
            offset = 0
            current_byte += 1 #move to next byte to disassemble

            if current_byte > len(binary):
                break        

            if isValidOpcode(opcode):
                if 1: #PROF HAD THIS HERE...CIRCLE BACK PRETTY SURE NOT NEEDED

                    opcode_data = GLOBAL_OPCODE_MAP[opcode]
                    ################################################################################
                    # REQUIRES MOD-RM BYTE SECTION
                    ################################################################################
                    if opcode_data[1]: #Require ModRM Byte
                        mnemonic = opcode_data[0]
                        modrm = binary[current_byte]
                        instruction_bytes += f" {binary[current_byte]:02x}"
                        current_byte += 1 #move to next byte in binary file  
                        mod, reg, rm = parseMODRM(modrm)

                        if opcode_data[0] == None:
                            mnemonic = GLOBAL_OPCODE_MAP[opcode][3][reg]

                        ################################################################################
                        # DIRECT REGISTER 0b11
                        ################################################################################
                        if mod == 0b11: # Direct Register
                            implemented = True

                            if opcode == LEA or opcode == CL_FLUSH:
                                outputList[f"{orig_index:08X}"] = f"{int(opcode) & 0xff:02x} db 0x{int(opcode) & 0xff:02x}"
                                current_byte -= 1
                                continue

                            elif opcode_data[2] == 'mr':
                                instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[rm]}, {GLOBAL_REGISTER_NAMES[reg]}"

                            elif opcode_data[2] == 'rm':
                                instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, {GLOBAL_REGISTER_NAMES[rm]}"
                            
                            elif opcode_data[2] == 'mi':
                                imm32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                imm32 = convert_twos_complement(imm32, 32)
                                instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[rm]}, {imm32}"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add imm32 to instruction

                        ################################################################################
                        # INDIRECT REG + DISP32 0b10
                        ################################################################################
                        elif mod == 0b10: # Indirect reg + disp32
                            implemented = True

                            if opcode_data[2] == 'mr':
                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[base]} + {disp32}], {GLOBAL_REGISTER_NAMES[reg]}"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)                                                                    
                                    else:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp32}], {GLOBAL_REGISTER_NAMES[reg]}"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)                                
                                else:
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]} + {disp32}], {GLOBAL_REGISTER_NAMES[reg]}"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)

                            elif opcode_data[2] == 'rm':
                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[base]} + {disp32}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                    else:
                                        instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp32}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                else:
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[rm]} + {disp32}]"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                           
                            elif opcode_data[2] == 'mi':
                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    imm32 = convert_int_to_bytes(binary, current_byte, 4, 8)
                                    imm32 = convert_twos_complement(imm32, 32)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[base]} + {disp32}], {imm32}"                                             
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                    else:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp32}], {imm32}"                                             
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                else:
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    imm32 = convert_int_to_bytes(binary, current_byte, 4, 8)
                                    imm32 = convert_twos_complement(imm32, 32)               
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]} + {disp32}], {imm32}"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)

                            elif opcode_data[2] == 'm':
                                mnemonic = opcode_data[3][reg] #opcode extension

                                if opcode == CL_FLUSH and mnemonic == 'clflush': # Consume next byte for 0x0FAE
                                    instruction_bytes += f" {binary[current_byte]:02x}"
                                    current_byte += 1 #move to next byte in binary file

                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[base]} + {disp32}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                    else:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp32}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                else:
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]} + {disp32}]"   
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)              

                        ################################################################################
                        # INDIRECT REG + DISP8 0b01
                        ################################################################################
                        elif mod == 0b01: # Indirect reg + disp8
                            implemented = True                  

                            if opcode_data[2] == 'mr':
                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[base]} + {disp8}], {GLOBAL_REGISTER_NAMES[reg]}"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction                                     
                                    else:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp8}], {GLOBAL_REGISTER_NAMES[reg]}"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                else:
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8) 
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]} + {disp8}], {GLOBAL_REGISTER_NAMES[reg]}"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 

                            elif opcode_data[2] == 'rm':
                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[base]} + {disp8}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction                                     
                                    else:
                                        instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp8}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                else:
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8) 
                                    instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[rm]} + {disp8}]"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 

                            elif opcode_data[2] == 'mi':
                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8)
                                    imm32 = convert_int_to_bytes(binary, current_byte, 1, 5)
                                    imm32 = convert_twos_complement(imm32, 32)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[base]} + {disp8}], {imm32}"                                             
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add imm32 bytes to instruction
                                    else:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp8}], {imm32}"                                             
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add imm32 bytes to instruction
                                else:
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8)
                                    imm32 = convert_int_to_bytes(binary, current_byte, 1, 5)
                                    imm32 = convert_twos_complement(imm32, 32)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]} + {disp8}], {imm32}"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add imm32 bytes to instruction 

                            elif opcode_data[2] == 'm':
                                mnemonic = opcode_data[3][reg] #opcode extension

                                if opcode == CL_FLUSH and mnemonic == 'clflush': # Consume next byte for 0x0FAE
                                    instruction_bytes += f" {binary[current_byte]:02x}"
                                    current_byte += 1 #move to next byte in binary file

                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes) 
                                    disp8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                    disp8 = convert_twos_complement(disp8, 8)
                                    if scale == 0b00:
                                        instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[base]} + {disp8}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                    else:
                                        instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale} + {GLOBAL_REGISTER_NAMES[base]} + {disp8}]"
                                        instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 
                                else:
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]} + {disp8}]"              
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)  #add disp8 byte to instruction 

                        ################################################################################
                        # INDRECT REG 0b00
                        ################################################################################
                        else: #if (mod == 0b00)
                            implemented = True

                            if opcode_data[2] == 'mr':
                                if rm == 0b101: #r/m32 operand is [disp32]  
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)                      
                                    instruction = f"{mnemonic} [{disp32}], {GLOBAL_REGISTER_NAMES[reg]}" 
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add disp32 to instruction 
                                elif rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale}], {GLOBAL_REGISTER_NAMES[reg]}"
                                else:
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]}], {GLOBAL_REGISTER_NAMES[reg]}"

                            elif opcode_data[2] == 'rm':
                                if rm == 0b101: #r/m32 operand is [disp32]
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32) 
                                    instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{disp32}]"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add disp32 to instruction 
                                elif rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[index]}*{2**scale}]"
                                else:
                                    instruction = f"{mnemonic} {GLOBAL_REGISTER_NAMES[reg]}, [{GLOBAL_REGISTER_NAMES[rm]}]"

                            elif opcode_data[2] == 'mi':
                                if rm == 0b101: #r/m32 operand is [disp32]
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    imm32 = convert_int_to_bytes(binary, current_byte, 4, 8)
                                    imm32 = convert_twos_complement(imm32, 32)                        
                                    instruction = f"{mnemonic} [{disp32}], {imm32}" 
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add disp32 to instruction
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add imm32 to instruction 
                                elif rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    imm32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    imm32 = convert_twos_complement(imm32, 32)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale}], {imm32}"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add imm32 to instruction                                             
                                else:
                                    imm32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    imm32 = convert_twos_complement(imm32, 32)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]}], {imm32}"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte) #add imm32 to instruction

                            elif opcode_data[2] == 'm':
                                mnemonic = opcode_data[3][reg] #opcode extension

                                if opcode == CL_FLUSH and mnemonic == 'clflush': # Consume next byte for 0x0FAE
                                    instruction_bytes += f" {binary[current_byte]:02x}"
                                    current_byte += 1 #move to next byte in binary file

                                if rm == 0b101: #r/32 operand is [disp32]
                                    disp32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                    disp32 = convert_twos_complement(disp32, 32)
                                    instruction = f"{mnemonic} [{disp32}]"
                                    instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)  #add disp32 to instruction 

                                if rm == 0b100: #If there is a sib byte
                                    scale, index, base, current_byte, instruction_bytes = handle_sib(binary, current_byte, instruction_bytes)
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[index]}*{2**scale}]"
                                else:
                                    instruction = f"{mnemonic} [{GLOBAL_REGISTER_NAMES[rm]}]"  

                        ################################################################################
                        # FINALIZING THE INSTRUCTION OUTPUT
                        ################################################################################
                        if implemented == True:
                            # print ('Adding to list ' + instruction)   #FOR DEBUG                             
                            outputList[f"{orig_index:08X}"] = f"{instruction_bytes:<40} {instruction}"
                        else:
                            outputList[f"{orig_index:08X}"] = f"{int(opcode) & 0xff:02x} db 0x{int(opcode) & 0xff:02x}"

                    ################################################################################
                    # NON-MODRM BYTE INSTRUCTIONS SECTION
                    ################################################################################
                    else:
                        # Handle opcodes that don't require ModRM byte
                        mnemonic = opcode_data[0]

                        if opcode_data[2] == 'id':  # Immediate 32-bit value
                            if len(binary) - current_byte < 4:
                                instruction_bytes, current_byte = consume_next_bytes(binary, 0, instruction_bytes, current_byte)
                            else:
                                imm32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                _, instruction_end_addr = consume_next_bytes(binary, 4, instruction_bytes, current_byte)
                                offset = calculate_offset(orig_index, instruction_end_addr, imm32)
                                
                                imm32 = convert_twos_complement(imm32, 32)
                                offset, addr = convert_twos_complement(offset, 32, True)
                                offsetList.append(addr)

                                if (opcode == JZ and mnemonic == 'jz offset_') or (opcode == JNZ and mnemonic == 'jnz offset_'):
                                    instruction_bytes += f" {binary[current_byte]:02x}"
                                    current_byte += 1 #move to next byte in binary file

                                if mnemonic == 'call offset_' or mnemonic == 'jmp offset_' or mnemonic == 'jz offset_' or mnemonic == 'jnz offset_':
                                    instruction = f"{mnemonic}{offset}"
                                else:
                                    instruction = f"{mnemonic} {imm32}"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)

                        elif opcode_data[2] == 'td':  # Immediate 32-bit value (moffs32)
                            if len(binary) - current_byte < 4:
                                instruction_bytes, current_byte = consume_next_bytes(binary, 0, instruction_bytes, current_byte)
                            else:
                                moffs32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                moffs32 = convert_twos_complement(moffs32, 32)
                                instruction = f"{mnemonic} [{moffs32}], eax"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)

                        elif opcode_data[2] == 'fd':  # Immediate 32-bit value (moffs32)
                            if len(binary) - current_byte < 4:
                                instruction_bytes, current_byte = consume_next_bytes(binary, 0, instruction_bytes, current_byte)
                            else:
                                moffs32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                moffs32 = convert_twos_complement(moffs32, 32)
                                instruction = f"{mnemonic} eax, [{moffs32}]"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)

                        elif opcode_data[2] == 'iw':  # Imm16
                            if len(binary) - current_byte < 2:
                                instruction_bytes, current_byte = consume_next_bytes(binary, 0, instruction_bytes, current_byte)
                            else:
                                imm16 = convert_int_to_bytes(binary, current_byte, 0, 2)
                                imm16 = convert_twos_complement(imm16, 16)
                                instruction = f"{mnemonic} {imm16}"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 2, instruction_bytes, current_byte)

                        elif opcode_data[2] == 'ib':  # Immediate byte (8-bit)
                            if len(binary) - current_byte < 1:
                                instruction_bytes, current_byte = consume_next_bytes(binary, 0, instruction_bytes, current_byte)
                            else:
                                imm8 = convert_int_to_bytes(binary, current_byte, 0, 1)
                                _, instruction_end_addr = consume_next_bytes(binary, 1, instruction_bytes, current_byte)
                                offset = calculate_offset(orig_index, instruction_end_addr, imm8)

                                imm8 = convert_twos_complement(imm8, 8)
                                offset, addr = convert_twos_complement(offset, 8, True)
                                offsetList.append(addr)

                                if mnemonic == 'jmp offset_' or mnemonic == 'jz offset_':
                                    instruction = f"{mnemonic}{offset}"
                                else:
                                    instruction = f"{mnemonic} {imm8}"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 1, instruction_bytes, current_byte)

                        elif opcode_data[2] == 'oi':  # Immediate for register operand (like mov eax, imm32)
                            if len(binary) - current_byte < 4:
                                instruction_bytes, current_byte = consume_next_bytes(binary, 0, instruction_bytes, current_byte)
                            else:
                                imm32 = convert_int_to_bytes(binary, current_byte, 0, 4)
                                imm32 = convert_twos_complement(imm32, 32)
                                instruction = f"{mnemonic} {imm32}"
                                instruction_bytes, current_byte = consume_next_bytes(binary, 4, instruction_bytes, current_byte)

                        elif opcode_data[2] == 'o':  # Register-only operand
                            instruction = f"{mnemonic}"

                        elif opcode_data[2] == 'zo':  # String operations (e.g., repne cmpsd)
                            if opcode == REPNE_CMPSD: # Consume next byte for 0xF2A7
                                instruction_bytes += f" {binary[current_byte]:02x}"
                                current_byte += 1 #move to next byte in binary file
                            instruction = f"{mnemonic}"

                        implemented = True

                        ################################################################################
                        # FINALIZING THE INSTRUCTION OUTPUT
                        ################################################################################
                        if implemented and instruction == '':
                            outputList[f"{orig_index:08X}"] = f"{int(opcode) & 0xff:02x} db 0x{int(opcode) & 0xff:02x}"
                        elif implemented:
                            # print('Adding to list ' + instruction) #FOR DEBUG
                            outputList[f"{orig_index:08X}"] = f"{instruction_bytes:<40} {instruction}"                  
                        else:
                            outputList[f"{orig_index:08X}"] = f"{int(opcode) & 0xff:02x} db 0x{int(opcode) & 0xff:02x}"
                #except:
                else:
                    outputList[f"{orig_index:08X}"] = f"{int(opcode) & 0xff:02x} db 0x{int(opcode) & 0xff:02x}"
                    current_byte = orig_index
            else:
                outputList[f"{orig_index:08X}"] = f"{int(opcode) & 0xff:02x} db 0x{int(opcode) & 0xff:02x}"

        printDisasm(outputList, offsetList)
    
    except Exception as e:
        print(f"Unexpected error during disassembly: {e}")
        printDisasm(outputList, offsetList)

def main():
    parser = argparse.ArgumentParser(description="Disassembler Project")
    parser.add_argument("-i", "--input_file", action="store", dest="input_file",
                        required=True, help="Input file that contains x86 code")
    args = parser.parse_args()

    # # Check if a file was provided
    if not args.input_file:
        print("Error: Please provide an input file.")
        return
    
    # Check if the file can be opened and read
    try:
        with open(args.input_file, "rb") as file:
            binary = file.read()
            if len(binary) == 0:
                raise ValueError("Error: Input file is empty")
            disassemble(binary)
    except FileNotFoundError:
        print("Error: File not found.")
    except PermissionError:
        print("Error: Permission denied to read file.")
    except IndexError:
        print("Error: Index out of range.")
    except ValueError as ve:
        print(ve)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == '__main__':
    main()
