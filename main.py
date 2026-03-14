import pygame
from logic import GameLogic
from display import Graphics, avater_OPTIONS, GAME_THEMES
from input import UserInput
import pygame_textinput

pygame.init()
screen = pygame.display.set_mode((1200, 680), pygame.RESIZABLE)
pygame.display.set_caption("Snakes and Ladders")
clock = pygame.time.Clock()

BOT_DELAY = 1500

STATE_MODE_SELECT, STATE_NAME_INPUT, STATE_GAME, STATE_avater_CUSTOMIZATION = 0, 1, 2, 3

def main():
    state = STATE_MODE_SELECT
    single_player = True
    bot_player = 1
    player_names_initial = ["Player 1", "Computer"] 

    graphics = Graphics(screen, player_names_initial) 
    user_input = UserInput()
    game_logic = None 

    bot_timer = 0
    dice_val = None
    running = True

    while running:
        now = pygame.time.get_ticks()
        events = pygame.event.get()

        if state == STATE_MODE_SELECT:
            screen.blit(pygame.transform.scale(graphics.bg_game, screen.get_size()), (0, 0))
            
            customize_btn = pygame.Rect(10, 650, 400, 80)
            single_btn = pygame.Rect(400, 450, 400, 80)
            multi_btn = pygame.Rect(400, 550, 400, 80)

            pygame.draw.rect(screen, (255, 193, 7), customize_btn, border_radius=10)
            pygame.draw.rect(screen, (76, 175, 80), single_btn, border_radius=10)
            pygame.draw.rect(screen, (76, 175, 80), multi_btn, border_radius=10)

            font = pygame.font.SysFont(None, 60)
            customize_text = font.render("Customize avaters", True, (255, 255, 255))
            single_text = font.render("Single Player", True, (255, 255, 255))
            multi_text = font.render("2 Players", True, (255, 255, 255))

            screen.blit(customize_text, (customize_btn.x + (customize_btn.width - customize_text.get_width()) // 2, 
                                        customize_btn.y + (customize_btn.height - customize_text.get_height()) // 2))
            screen.blit(single_text, (single_btn.x + (single_btn.width - single_text.get_width()) // 2, 
                                      single_btn.y + (single_btn.height - single_text.get_height()) // 2))
            screen.blit(multi_text, (multi_btn.x + (multi_btn.width - multi_text.get_width()) // 2, 
                                     multi_btn.y + (multi_btn.height - multi_text.get_height()) // 2))

            for e in events:
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    if single_btn.collidepoint(e.pos):
                        single_player = True
                        graphics.player_names = ["Player 1", "Computer"] 
                        user_input.textinput1.value = "" 
                        user_input.textinput2.value = "" 
                        state = STATE_NAME_INPUT
                    elif multi_btn.collidepoint(e.pos):
                        single_player = False
                        graphics.player_names = ["Player 1", "Player 2"]
                        user_input.textinput1.value = "" 
                        user_input.textinput2.value = "" 
                        state = STATE_NAME_INPUT
                    elif customize_btn.collidepoint(e.pos):
                        state = STATE_avater_CUSTOMIZATION
                        graphics.current_customizing_player = 0 
            
            pygame.display.update()

        elif state == STATE_NAME_INPUT:
            screen.blit(pygame.transform.scale(graphics.bg_game, screen.get_size()), (0, 0))
            rect1, rect2, btn_rect, back_btn_rect_name_input = graphics.draw_name_input_screen(user_input.textinput1, user_input.textinput2, user_input.current_input, single_player)
            
            action = user_input.handle_name_input(events, rect1, rect2, btn_rect, single_player, back_btn_rect_name_input)
            if action == "QUIT":
                running = False
            elif action == "CONTINUE":
                final_player_names = [user_input.textinput1.value]
                if not single_player:
                    final_player_names.append(user_input.textinput2.value)
                else:
                    final_player_names.append("Computer")
                
                graphics.player_names = final_player_names
                game_logic = GameLogic(final_player_names)
                
                state = STATE_GAME 
                graphics.current_customizing_player = 0 
                
            elif action == "BACK":
                user_input.textinput1.value = "" 
                user_input.textinput2.value = "" 
                state = STATE_MODE_SELECT
            
            pygame.display.update()

        elif state == STATE_avater_CUSTOMIZATION:
            screen.blit(pygame.transform.scale(graphics.bg_game, screen.get_size()), (0, 0))
            graphics.draw_avater_customization_screen()
            
            back_btn_rect = pygame.Rect(1200, 50, 100, 50) 
            pygame.draw.rect(screen, (244, 67, 54), back_btn_rect, border_radius=10)
            back_text = graphics.font.render("Back", True, (255, 255, 255))
            screen.blit(back_text, (back_btn_rect.centerx - back_text.get_width() // 2, back_btn_rect.centery - back_text.get_height() // 2))

            for e in events:
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    if back_btn_rect.collidepoint(e.pos): 
                        state = STATE_MODE_SELECT
                    
                    for option_data in graphics.avater_option_rects:
                        if option_data['rect'].collidepoint(e.pos):
                            graphics.player_avaters[graphics.current_customizing_player] = option_data['avater_info']
                            break
                    
                    for theme_data in graphics.theme_option_rects:
                        if theme_data['rect'].collidepoint(e.pos):
                            graphics.selected_theme = theme_data['theme_info']
                            break

                    if graphics.next_player_btn_rect and graphics.next_player_btn_rect.collidepoint(e.pos):
                        if graphics.current_customizing_player < len(graphics.player_names) - 1:
                            graphics.current_customizing_player += 1
                        else:
                            state = STATE_MODE_SELECT
                            graphics.current_customizing_player = 0 
                            
            pygame.display.update()

        elif state == STATE_GAME:
            screen.blit(pygame.transform.scale(graphics.bg_game, screen.get_size()), (0, 0)) 
            graphics.draw_board(graphics.player_names, game_logic.current_player, dice_val, game_logic.extra_roll, game_logic.game_over)
            
            back_to_menu_btn_rect = graphics.draw_game_ui_buttons()

            graphics.draw_players(game_logic.positions)

            if game_logic.last_moved_player is not None:
                graphics.draw_dotted_path(game_logic.prev_positions[game_logic.last_moved_player], game_logic.visual_positions[game_logic.last_moved_player], game_logic.last_moved_player)
            
            if game_logic.game_over:
                play_rect, quit_rect = graphics.draw_victory(graphics.player_names[game_logic.current_player])
                for e in events:
                    if e.type == pygame.QUIT:
                        running = False
                    elif e.type == pygame.MOUSEBUTTONDOWN:
                        if play_rect.collidepoint(e.pos):
                            state = STATE_MODE_SELECT
                            game_logic.reset_game()
                            dice_val = None
                            user_input.textinput1.value = "" 
                            user_input.textinput2.value = "" 
                            graphics.player_avaters = [avater_OPTIONS[i % len(avater_OPTIONS)] for i in range(len(graphics.player_names))] 
                            graphics.selected_theme = GAME_THEMES[0] 
                        elif quit_rect.collidepoint(e.pos):
                            running = False
                pygame.display.update()
                continue

            for e in events: 
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    if back_to_menu_btn_rect.collidepoint(e.pos):
                        state = STATE_MODE_SELECT 
                        game_logic.reset_game() 
                        dice_val = None 
                        user_input.textinput1.value = "" 
                        user_input.textinput2.value = "" 
                        break 
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_e:
                        game_logic.game_over = True
                        game_logic.current_player = game_logic.current_player 
                        
            action = user_input.handle_game_input(events, single_player, game_logic.current_player, bot_player)
            if action == "QUIT":
                running = False
            elif action == "ROLL":
                dice_val = graphics.roll_dice_animation(graphics.player_names, game_logic.current_player, game_logic.positions, game_logic.game_over, game_logic.extra_roll)
                game_logic.move_player(dice_val)
                bot_timer = now

            if single_player and game_logic.current_player == bot_player and now - bot_timer > BOT_DELAY and not game_logic.game_over:
                dice_val = graphics.roll_dice_animation(graphics.player_names, game_logic.current_player, game_logic.positions, game_logic.game_over, game_logic.extra_roll)
                game_logic.move_player(dice_val)
                bot_timer = now

            pygame.display.update()
            clock.tick(30)

    pygame.quit()

if __name__ == '__main__':
    main()