import pygame
from pygame.locals import *
import re
import sys
import psutil
from parser import BASICParser


class MainProcess():
    def __init__(self):
        self.main_window_size_width = 1980
        self.main_window_size_height = 1080
        self.code_window_width = 0
        self.code_window_height = 800
        self.game_view_width = 768
        self.game_view_height = 432
        self.font_size_offset = 1
        self.cx = 0
        self.cy = 0
        self.select_start_cx = 0
        self.select_end_cx = 0
        self.sy = 0
        self.select_position = []
        self.select_direction_y = False
        self.select_direction = False
        self.key_wait = 1
        self.chr_input_lock = False
        self.err_flag = None
        self.clbp_flag = False
        self.function_No =   [' F1',  ' F2',  ' F3',    ' F4',  ' F5',  ' F6', ' F7', ' F8', ' F9', 'F10', 'F11', 'F12']
        self.function_menu = ['File', 'Edit', 'Select', 'View', 'Move', 'Run', 'Help', '', '', '', '', '',
                              'New',  'Open', '', '','Save', 'Save As', '', '', 'Quit', '', '', '',
                              'Copy', 'Cut', 'Paste', 'S.All', '', '', '', '', '', '', '', '',
                              'F.Scr', '', '', '', '', '', '', '', '', '', '', '',
                              '↑Cursor', '↓Cursor', '←Cursor', '→Cursor', 'Home', 'End', '', '', '', '', '', '',
                              'Run', 'Stop', '', '', 'Build', '', '', '', '', '', '', '',
                              'Help', '', '', '', 'About', '', '', '', '', '', '', '']
        self.func_page = 0
        self.source_code_dict = {}
        self.loop_info_dict = {}
        
        self.global_variable_dict = {}
        self.system_code_dict = {0: ''}
        self.clipboard_supported = False
        self.clipboard_text = ''
        self.error_message = ''
        self.parser = BASICParser()

    def CreateMainWindow(self):
        pygame.init()
        monitor_info = pygame.display.Info()
        self.monitor_w = monitor_info.current_w
        self.monitor_h = monitor_info.current_h
        self.scale_w = self.monitor_w / self.main_window_size_width
        self.scale_h = self.monitor_h / self.main_window_size_height
        self.game_view_width = int(768 * self.scale_w * 0.95)
        self.game_view_height = int(432 * self.scale_h * 0.95)
        self.code_window_width = self.monitor_w / 2
        self.code_window_height = self.monitor_h - 68
        self.EditorLayers = {'cursor' : pygame.Surface((self.code_window_width-22, self.code_window_height-40), pygame.SRCALPHA),
                            'code' : pygame.Surface((self.code_window_width, self.code_window_height), pygame.SRCALPHA),
                            'grph1' : pygame.Surface((self.game_view_width, self.game_view_height), pygame.SRCALPHA),
                            'grph2' : pygame.Surface((self.game_view_width, self.game_view_height), pygame.SRCALPHA),
                            'text' : pygame.Surface((self.game_view_width, self.game_view_height), pygame.SRCALPHA),
                            'function' : pygame.Surface((self.monitor_w, 50), pygame.SRCALPHA),
                            'inspector' : pygame.Surface((self.monitor_w - self.code_window_width - 20, self.monitor_h - self.game_view_height - 212), pygame.SRCALPHA),
                            'inspector_text' : pygame.Surface((self.monitor_w - self.code_window_width - 40, self.monitor_h - self.game_view_height - 252), pygame.SRCALPHA)
                            }

        print(f'画面サイズ: {self.monitor_w}x{self.monitor_h}')
        clock = pygame.time.Clock()
        screen = pygame.display.set_mode((self.monitor_w, self.monitor_h))
        try:
            pygame.scrap.init()
            self.clipboard_supported = pygame.scrap.get_init()
        except Exception:
            self.clipboard_supported = False
        # Modern dark theme background
        screen.fill((25, 25, 45))  # Dark blue-gray background
        self.font1 = pygame.font.SysFont('HackGen35 Console', 18)
        self.font2 = pygame.font.SysFont('HackGen35 Console', 16)  # Slightly smaller for modern look
        self.font3 = pygame.font.SysFont('HackGen Console', 22)  # Adjusted size
        self.font_size_offset = int(14 * self.scale_w)  # Adjust font size based on scale
        self.game_font = pygame.font.SysFont('HackGen35 Console', self.font_size_offset)
        pygame.display.set_caption('Pluto-BASIC(x64)')
        mem = psutil.virtual_memory()
        mem.available
        mem.total

        # Code editor panel with modern styling
        pygame.draw.rect(self.EditorLayers['code'], (25, 25, 45), (0, 0, self.code_window_width, self.code_window_height), 0)  # Fill with dark color
        pygame.draw.rect(self.EditorLayers['code'], (80, 80, 120), (0, 0, self.code_window_width, self.code_window_height), 2)  # Thin border
        pygame.draw.rect(self.EditorLayers['code'], (60, 60, 90), (2, 2, self.code_window_width - 4, 35))  # Header background
        pygame.draw.line(self.EditorLayers['code'], (100, 100, 140), (20, 37), (self.code_window_width - 20, 37), 1)  # Separator line
        pygame.draw.rect(self.EditorLayers['code'], (80, 80, 120), (20, 20, 1, self.code_window_height - 40))  # Line number gutter

        # Game view panel
        pygame.draw.rect(screen, (25, 25, 45), (self.code_window_width, 0, self.monitor_w - self.code_window_width, self.game_view_height + 50), 0)
        pygame.draw.rect(screen, (80, 80, 120), (self.code_window_width, 0, self.monitor_w - self.code_window_width, self.game_view_height + 50), 2)
        pygame.draw.rect(screen, (60, 60, 90), (self.code_window_width + 1, 5, self.monitor_w - self.code_window_width - 2, 20))  # Game view header

        # Game view content areas
        pygame.draw.rect(self.EditorLayers['grph1'], (0, 0, 0), (0, 0, self.game_view_width, self.game_view_height))  # Dark background
        pygame.draw.rect(self.EditorLayers['grph2'], (0, 0, 0), (0, 0, self.game_view_width, self.game_view_height))
        pygame.draw.rect(self.EditorLayers['text'], (0, 0, 0), (0, 0, self.game_view_width, self.game_view_height))

        #Inspector Title bar background
        pygame.draw.rect(screen, (40, 40, 60), (self.code_window_width + 1, self.game_view_height + 55, self.monitor_w - self.code_window_width - 2, self.monitor_h - self.game_view_height - 510), 0)
        pygame.draw.rect(screen, (80, 80, 120), (self.code_window_width + 1, self.game_view_height + 55, self.monitor_w - self.code_window_width - 2, self.monitor_h - self.game_view_height - 512), 2)
        
        # Titles with modern colors
        title_ins_main = self.font2.render('Inspector', True, (220, 220, 240))
        title_code = self.font2.render('Code Editor', True, (220, 220, 240))
        title_run = self.font2.render('Game View', True, (220, 220, 240))
        self.EditorLayers['code'].blit(title_code, ((self.monitor_w - self.code_window_width) / 2 - 50, 10))
        screen.blit(title_ins_main, (self.code_window_width + (self.monitor_w - self.code_window_width) / 2 - 40, self.game_view_height + 56))
        screen.blit(title_run, (self.code_window_width + (self.monitor_w - self.code_window_width) / 2 - 40, 8))
        
        self.FunctionMenuController(pygame, self.func_page)
        self.InspectorWindow(pygame)
        self.BASIC_EditorMainHandler(pygame, screen, clock)


    def InspectorWindow(self, pygame):
        # Inspector panel
        inspector_width = self.monitor_w - self.code_window_width - 20
        inspector_height = self.monitor_h - self.game_view_height - 212
        pygame.draw.rect(self.EditorLayers['inspector'], (25, 25, 45), (0, 0, inspector_width, inspector_height), 0)
        pygame.draw.rect(self.EditorLayers['inspector'], (80, 80, 120), (0, 0, inspector_width, inspector_height), 2)
        pygame.draw.rect(self.EditorLayers['inspector'], (60, 60, 90), (1, 1, inspector_width - 2, 25))  # Title bar
        
        title_var_info = self.font2.render('Variables', True, (220, 220, 240))
        ins_subtitle = self.font2.render(f'{"Name":<24} {"Value":<36} {"Type":<6}', True, (150, 150, 200))
        self.EditorLayers['inspector'].blit(title_var_info, ((inspector_width - title_var_info.get_rect().width) / 2, 5))
        self.EditorLayers['inspector'].blit(ins_subtitle, (10, 30))
        # Display variables
        y_offset = 60
        for var_name, (var_type, var_value) in self.global_variable_dict.items():
            if var_name == 0:
                continue
            var_text = f'{str(var_name)[:24]:<24} {str(var_value)[:36]:<36} ({var_type:<6})'
            text_surf = self.font2.render(var_text, True, (200, 200, 255))
            self.EditorLayers['inspector'].blit(text_surf, (10, y_offset))
            y_offset += 20


    def FunctionMenuController(self, pygame, func_page):
        btn_gap = 4    # ボタン間の隙間
        block_gap = 40  # ブロック間の隙間

        btn_w = (self.monitor_w - block_gap * 2 - btn_gap * 9) // 12
        for i in range(12):
            block_num = i // 4
            btn_num = i % 4
            frect_x = (block_num * (btn_w * 4 + btn_gap * 3 + block_gap)) + (btn_num * (btn_w + btn_gap))
            
            pygame.draw.rect(self.EditorLayers['function'], (200, 200, 200), (frect_x, 0, btn_w - 2, 50))
    
            text_surf = self.font3.render(self.function_No[i], True, (0, 0, 0))
            fn_text_w = text_surf.get_width()
            fn_x = frect_x + btn_w - fn_text_w - 8
            self.EditorLayers['function'].blit(text_surf, (fn_x, 1))
            text_surf2 = self.font3.render(self.function_menu[i + func_page * 12], True, (65, 105, 225))
            self.EditorLayers['function'].blit(text_surf2, (frect_x + 8, 22))


    def ScreenUpdates(self, pygame, screen, clock):
        right_panel_w = self.monitor_w - self.code_window_width  # 右パネル全体の幅
        view_x = self.code_window_width + (right_panel_w - self.game_view_width) / 2
        view_y = 35
        screen.blit(self.EditorLayers['code'], (0, 5))
        screen.blit(self.EditorLayers['grph1'], (view_x, view_y))
        screen.blit(self.EditorLayers['grph2'], (view_x, view_y))
        screen.blit(self.EditorLayers['text'], (view_x, view_y))
        screen.blit(self.EditorLayers['function'], (0, self.monitor_h - 50))
        screen.blit(self.EditorLayers['cursor'], (21, 43))
        screen.blit(self.EditorLayers['inspector'], (self.code_window_width + 10, self.monitor_h - 63 - (self.monitor_h - self.game_view_height - 212)))
        
        pygame.draw.rect(screen, (25, 25, 45), (self.code_window_width + 10, self.game_view_height + 83, 200, 20))
        pygame.draw.rect(screen, (25, 25, 45), (self.code_window_width + 10, self.game_view_height + 104, self.monitor_w - self.code_window_width - 10, 24))
        debug_text = self.font2.render(f'cx:{self.cx} cy:{self.cy}', True, (200, 200, 200))
        screen.blit(debug_text, (self.code_window_width + 10, self.game_view_height + 83))
        error_text = self.font2.render(self.error_message, True, (255, 100, 100))  # 赤色
        screen.blit(error_text, (self.code_window_width + 10, self.game_view_height + 104))

        pygame.display.update()
        clock.tick(30)


    def BASIC_EditorMainHandler(self, pygame, screen, clock):
        basic_run = True
        
        while basic_run:
            for event in pygame.event.get():
                if event.type == QUIT:
                    basic_run = False
                inst_run = self.KeyboardInputController(pygame, event)
            if inst_run:
                result = self.parser.SingleRunningMode(pygame, self.system_code_dict.get(self.cy, ''), self)
                if result:
                    self.error_message = result
                self.cx = 0
                self.cy += 1
                inst_run = False
            self.InspectorWindow(pygame)
            self.CursorSpriteLayer(pygame)
            self.ScreenUpdates(pygame, screen, clock)


    def CursorSpriteLayer(self, pygame):
        self.EditorLayers['cursor'].fill((0, 0, 0, 0))

        if self.clbp_flag:
            start, end = self.GetSelectionBounds()
            width = max(0, (end - start) * 11)
            pygame.draw.rect(self.EditorLayers['cursor'], [200, 200, 200, 128], [start * 11, self.cy * 24, width, 22])

        if (pygame.time.get_ticks() // 500) % 2 == 0:
            pygame.draw.rect(self.EditorLayers['cursor'], (255, 255, 255), (self.cx * 11, self.cy * 24, 11, 22))


    def KeyboardInputController(self, pygame, event):

        if event is not None and event.type == pygame.KEYUP:
            pygame.key.set_repeat(200, 100)
        #--- Character input
        if event is not None and event.type == pygame.TEXTINPUT:            
            if not self.chr_input_lock:
                scd_line = self.system_code_dict.get(self.cy, '')
                upper_txt, width = self.SmartUpperChanges(event.text, scd_line)
                scd_line = scd_line[:self.cx] + upper_txt + scd_line[self.cx:]
                self.cx += width
                self.system_code_dict[self.cy] = scd_line
                self.SourceCodeReset(pygame, False, scd_line)
        #--- CTRL key
        select_on_keys = pygame.key.get_pressed()
        ctrl_pressed = select_on_keys[pygame.K_LCTRL] or select_on_keys[pygame.K_RCTRL]
        #---SHIFT key
        shift_pressed = select_on_keys[pygame.K_LSHIFT] or select_on_keys[pygame.K_RSHIFT]
        #--- Program finish   [CTRL + Q]
        if ctrl_pressed and select_on_keys[pygame.K_q]:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            #--- Cursor move DOWN
            if event.key == pygame.K_DOWN:
                if (self.cy + 2) * 24 + 40 < self.code_window_height:
                    self.cy += 1
                    self.sy = -1
                self.system_code_dict[self.cy] = self.source_code_dict.get(self.cy, '')
                self.clbp_flag = False
                self.select_direction = False
                self.select_direction_y = False
                self.select_start_cx = 0
                self.select_end_cx = 0

            #--- Cursor move UP
            if event.key == pygame.K_UP:
                if self.cy > 1:
                    self.cy -= 1
                    self.sy = 1
                else:
                    self.cy = 0
                self.system_code_dict[self.cy] = self.source_code_dict.get(self.cy, '')
                self.clbp_flag = False
                self.select_direction = False
                self.select_direction_y = False
                self.select_start_cx = 0
                self.select_end_cx = 0

            #--- Cursor move RIGHT
            elif event.key == pygame.K_RIGHT:
                if shift_pressed:
                    if not self.clbp_flag:
                        self.select_start_cx = self.cx
                        self.clbp_flag = True
                    if (self.cx + 1) * 11 < self.code_window_width - 30:
                        self.cx += 1
                    self.select_end_cx = self.cx
                else:
                    self.clbp_flag = False
                    self.select_direction = False
                    self.select_start_cx = 0
                    self.select_end_cx = 0
                    if (self.cx + 1) * 11 < self.code_window_width - 30:
                        self.cx += 1

            #--- Cursor move LEFT
            elif event.key == pygame.K_LEFT:
                if shift_pressed:
                    if not self.clbp_flag:
                        self.select_end_cx = self.cx
                        self.clbp_flag = True
                    if self.cx > 0:
                        self.cx -= 1
                    self.select_start_cx = self.cx
                else:
                    self.clbp_flag = False
                    self.select_direction = False
                    self.select_end_cx = 0
                    self.select_start_cx = 0
                    if self.cx > 0:
                        self.cx -= 1
                    else:
                        self.cx = 0

            #--- HOME Position
            elif select_on_keys[pygame.K_HOME]:
                target = 0
                if shift_pressed:
                    if not self.clbp_flag:
                        self.select_start_cx = self.cx
                        self.clbp_flag = True
                    self.select_end_cx = target
                else:
                    self.clbp_flag = False
                    self.select_direction = False
                    self.select_start_cx = 0
                    self.select_end_cx = 0
                self.cx = target

            #--- End Position
            elif select_on_keys[pygame.K_END]:
                scd_line = self.system_code_dict.get(self.cy, '')
                if not scd_line:
                    scd_line = self.source_code_dict.get(self.cy, '')
                target = len(scd_line)
                if shift_pressed:
                    if not self.clbp_flag:
                        self.select_start_cx = self.cx
                        self.clbp_flag = True
                    self.select_end_cx = target
                else:
                    self.clbp_flag = False
                    self.select_direction = False
                    self.select_start_cx = 0
                    self.select_end_cx = 0
                self.cx = target
            #--- Copy / Cut / Paste / Select All
            elif ctrl_pressed and event.key == pygame.K_c:
                self.ClipboardController(pygame, 'copy')
            elif ctrl_pressed and event.key == pygame.K_x:
                self.ClipboardController(pygame, 'cut')
            elif ctrl_pressed and event.key == pygame.K_v:
                self.ClipboardController(pygame, 'paste')
            elif ctrl_pressed and event.key == pygame.K_a:
                current_line = self.GetCurrentLine()
                self.select_start_cx = 0
                self.select_end_cx = len(current_line)
                self.clbp_flag = True
                self.select_direction = True
            #---Backspace
            elif select_on_keys[pygame.K_BACKSPACE]:
                scd_line = self.system_code_dict.get(self.cy, '')

                if self.cx > 0:
                    scd_line = scd_line[:self.cx-1] + scd_line[self.cx:]
                    self.cx -= 1
                self.system_code_dict[self.cy] = scd_line
                self.SourceCodeReset(pygame, False, scd_line)
            #---Delete
            elif select_on_keys[pygame.K_DELETE]:   
                scd_line = self.system_code_dict.get(self.cy, '')
                if self.cx < len(scd_line):
                    self.system_code_dict[self.cy] = scd_line[:self.cx] + scd_line[self.cx + 1:]
                    self.SourceCodeReset(pygame, False, scd_line)
            elif select_on_keys[pygame.K_ESCAPE]:
                self.func_page = 0
                self.FunctionMenuController(pygame, self.func_page)
            elif select_on_keys[pygame.K_F1]:
                self.func_page = 1
                self.FunctionMenuController(pygame, self.func_page)
            elif select_on_keys[pygame.K_F2]:
                self.func_page = 2
                self.FunctionMenuController(pygame, self.func_page)
            elif select_on_keys[pygame.K_F3]:
                self.func_page = 3
                self.FunctionMenuController(pygame, self.func_page)
            elif select_on_keys[pygame.K_F4]:
                self.func_page = 4
                self.FunctionMenuController(pygame, self.func_page)
            
            #--- Enter
            elif select_on_keys[pygame.K_RETURN]:
                #--- Direct / Programmable mode judgement
                scd_line = self.system_code_dict.get(self.cy, '')
                is_programmable = bool(re.match(r'^\s*(\d+)\s+', scd_line))
                if is_programmable:
                    line_no = int(re.match(r'^\s*(\d+)\s+', scd_line).group(1))
                    self.source_code_dict[line_no] = scd_line
                    self.cy = 0
                    self.cx = 0
                else:
                    return True


    def SmartUpperChanges(self, text, line):
        in_string = line[:self.cx].count('"') % 2 == 1
        is_rem = bool(re.match(r"^\s*REM\s", line))
        is_comment = "'" in line[:self.cx]

        result = ''
        width = 0
        for char in text:
            if ord(char) > 0x7F:
                result += char
                width += 2  # 全角は2カウント
            else:
                if in_string or is_rem or is_comment:
                    result += char
                else:
                    result += char.upper()
                width += 1  # 半角は1カウント
        return result, width  # タプルで返す


    def SourceCodeReset(self, pygame, dbyte, text):
        if dbyte == False:
            edt_x = 21 + (self.cx * 11)
            edt_y = self.cy * 24 + 40
            pygame.draw.rect(self.EditorLayers['code'], (40, 40, 60), (21, edt_y, self.code_window_width - 22, 21))
            text_code = self.font1.render(text, True, (255,255,255))
            self.EditorLayers['code'].blit(text_code, (21, edt_y))
            return
        elif dbyte == True:
            pygame.draw.rect(self.EditorLayers['code'], (40, 40, 60), (0, self.cy * 21, 640, 21))
            # 変換中（IME入力時）
            self.fixed_text = self.system_code_dict.get(self.cy, '')
            text_surf = self.font1.render(self.fixed_text, True, (255, 255, 255))
            self.EditorLayers['code'].blit(text_surf, (0, self.cy * 19))
            
            comp_x = self.cx * 8 
            surf2 = self.font1.render(self.composing, True, (0, 200, 255))
            self.EditorLayers['code'].blit(surf2, (comp_x, self.cy * 19))


    def GetCurrentLine(self):
        line = self.system_code_dict.get(self.cy, '')
        if line == '':
            line = self.source_code_dict.get(self.cy, '')
        return line

    def SetCurrentLine(self, pygame, text):
        self.system_code_dict[self.cy] = text
        self.SourceCodeReset(pygame, False, text)

    def GetSelectionBounds(self):
        start = min(self.select_start_cx, self.select_end_cx)
        end = max(self.select_start_cx, self.select_end_cx)
        return start, end

    def GetSelectedText(self):
        if not self.clbp_flag:
            return ''
        current_line = self.GetCurrentLine()
        start, end = self.GetSelectionBounds()
        return current_line[start:end]

    def DeleteSelection(self, pygame):
        if not self.clbp_flag:
            return self.GetCurrentLine()
        current_line = self.GetCurrentLine()
        start, end = self.GetSelectionBounds()
        new_line = current_line[:start] + current_line[end:]
        self.cx = start
        self.clbp_flag = False
        self.select_start_cx = 0
        self.select_end_cx = 0
        self.select_direction = False
        self.select_direction_y = False
        self.SetCurrentLine(pygame, new_line)
        return new_line

    def GetClipboardText(self):
        if self.clipboard_supported:
            try:
                data = pygame.scrap.get(pygame.SCRAP_TEXT)
                if data:
                    return data.decode('utf-8', errors='ignore')
            except Exception:
                pass
        return self.clipboard_text

    def SetClipboardText(self, pygame, text):
        self.clipboard_text = text
        if self.clipboard_supported:
            try:
                pygame.scrap.put(pygame.SCRAP_TEXT, text.encode('utf-8'))
            except Exception:
                pass

    def ClipboardController(self, pygame, action):
        if action == 'copy':
            selected = self.GetSelectedText()
            if selected == '':
                selected = self.GetCurrentLine()
            if selected:
                self.SetClipboardText(pygame, selected)
        elif action == 'cut':
            if self.clbp_flag:
                selected = self.GetSelectedText()
                if selected:
                    self.SetClipboardText(pygame, selected)
                    self.DeleteSelection(pygame)
        elif action == 'paste':
            paste_text = self.GetClipboardText()
            if paste_text:
                if self.clbp_flag:
                    self.DeleteSelection(pygame)
                current_line = self.GetCurrentLine()
                new_line = current_line[:self.cx] + paste_text + current_line[self.cx:]
                self.cx += len(paste_text)
                self.SetCurrentLine(pygame, new_line)
        return

if __name__ == '__main__':
    ApplicationRun = MainProcess()
    ApplicationRun.CreateMainWindow()