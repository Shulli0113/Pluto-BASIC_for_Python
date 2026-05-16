import re
import sys
import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from plutobasic_editor_x64 import MainProcess 

class BASICParser():
    def __init__(self):
        self.text_x = 0
        self.text_y = 0
        self.graphic_x = 0
        self.graphic_y = 0

    def SingleRunningMode(self, pygame, single_instruct, main_instance):
        instructions = self.SplitInstruction(single_instruct)
        for instruct in instructions:
            pattern = r'^(\w+)\s*(.*?)\s*$'
            match = re.match(pattern, instruct)
            if match:
                instruct_name = match.group(1)
                instruct_args = match.group(2)
        
            match instruct_name:
                case 'CLS':
                    arg = instruct_args.strip()
                    if arg == '':
                        # コードビュー消去
                        pygame.draw.rect(main_instance.EditorLayers['code'], (40, 40, 60), (21, 38, main_instance.code_window_width-21, main_instance.code_window_height-38))
                        main_instance.cy = 0
                        main_instance.cx = 0
                        main_instance.system_code_dict = {0: ''}
                    elif arg == '1':
                        # テキストレイヤー消去
                        main_instance.EditorLayers['text'].fill((0, 0, 0))
                    elif arg == '2':
                        # グラフィックレイヤー消去
                        main_instance.EditorLayers['grph1'].fill((0, 0, 0))
                        main_instance.EditorLayers['grph2'].fill((0, 0, 0))
                    else:
                        # 全レイヤー消去
                        main_instance.EditorLayers['text'].fill((0, 0, 0))
                        main_instance.EditorLayers['grph1'].fill((0, 0, 0))
                        main_instance.EditorLayers['grph2'].fill((0, 0, 0))
                
                case 'PRINT':
                    text = instruct_args.strip()
                    if text in main_instance.global_variable_dict:
                        var_type, var_value = main_instance.global_variable_dict[text]
                        text = str(var_value)
                    elif '"' in text or '$' in text or '+':
                        # 文字列リテラルや式の処理
                        try:
                            eval_dict = {}
                            eval_sdict = {}
                            for k, (t, v) in main_instance.global_variable_dict.items():
                                if t == 'integer' or t == 'float':
                                    eval_dict[k] = str(v)
                                if t == 'string':
                                    eval_sdict[k.replace('$', '')] = v

                            text = eval(text.replace('$', ''), {"__builtins__": {}}, {**eval_dict, **eval_sdict})
                        except Exception as e:
                            return f'TypeError: Invalid expression in PRINT statement : "{text}"'
                    # テキストレイヤーに文字列を描画
                    self.TextDraw(pygame, main_instance, text.strip('"'))
                
                case 'LOCATE':
                    # テキスト描画位置の指定
                    coords = instruct_args.split(',')
                    if len(coords) == 2:
                        x, y = map(int, coords)
                        self.text_x = x * int(10 * main_instance.scale_w)   # Assuming each character is 11 pixels wide
                        self.text_y = y * int(12 * main_instance.scale_h)   # Assuming each line is 24 pixels tall
                
                case _ if re.match(r'^[A-Z][A-Z0-9_]*\$?\s*=', instruct):
                    #変数代入の処理
                    var_name, var_value = map(str.strip, instruct.split('=', 1))
    
                    if var_name.endswith('$'):
                    # 文字列変数
                        if re.match(r'^".*"$', var_value):
                            # A$="abc"
                            main_instance.global_variable_dict[var_name] = ('string', var_value.strip('"'))
                        else:
                            # C$=A$+B$
                            try:
                                eval_sdict = {}
                                for k, (t, v) in main_instance.global_variable_dict.items():
                                    if t == 'string':
                                        eval_sdict[k.replace('$', '')] = v
                                result = eval(var_value.replace('$', ''), {"__builtins__": {}}, eval_sdict)
                                main_instance.global_variable_dict[var_name] = ('string', str(result))
                            except Exception as e:
                                return f'TypeError: Invalid value for variable assignment : "{var_name}"'
                    else:
                        # 数値変数
                        if re.match(r'^-?\d+$', var_value):
                            # A=100
                            main_instance.global_variable_dict[var_name] = ('integer', int(var_value))
                        elif re.match(r'^-?\d+\.\d+$', var_value):
                            # A=3.14
                            main_instance.global_variable_dict[var_name] = ('float', float(var_value))
                        else:
                            # C=A+B
                            try:
                                eval_dict = {}
                                for k, (t, v) in main_instance.global_variable_dict.items():
                                    if t == 'integer' or t == 'float':
                                        eval_dict[k] = v
                                result = eval(var_value, {"__builtins__": {}}, eval_dict)
                                main_instance.global_variable_dict[var_name] = ('integer', result)
                            except Exception as e:
                                return f'TypeError: Invalid value for variable assignment : "{var_name}"'
        return 'OK'


    def SplitInstruction(self, line):
        instructions = []
        current_instruction = ''
        in_string = False
        for char in line:
            if char == '"':
                in_string = not in_string
                current_instruction += char
            elif char == ':' and not in_string:
                instructions.append(current_instruction.strip())
                current_instruction = ''
            else:
                current_instruction += char
        if current_instruction.strip():
            instructions.append(current_instruction.strip())
        return instructions


    def TextDraw(self, pygame, main_instance, text):
        text_surface = main_instance.game_font.render(text, True, (255, 255, 255))
        main_instance.EditorLayers['text'].blit(text_surface, (self.text_x, self.text_y))
        self.text_x = 0
        self.text_y += int(12 * main_instance.scale_h)
        if self.text_x >= main_instance.game_view_width - 4:
            self.text_x = 0
            self.text_y += text_surface.get_height()



    def RuntimeMode(self, pygame, single_instruct):
        pass
