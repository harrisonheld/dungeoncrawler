from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class PlayerIntent:
    dx: int = 0
    dy: int = 0
    wait: bool = False
    cast_ranged: bool = False
    open_spell_menu: bool = False
    open_look_menu: bool = False
    open_pickup_menu: bool = False
    open_equipment_menu: bool = False
    cycle_spell: bool = False
    target_prev: bool = False
    target_next: bool = False
    target_confirm: bool = False
    target_cancel: bool = False
    menu_left: bool = False
    menu_right: bool = False
    zoom_in: bool = False
    zoom_out: bool = False
    quit: bool = False


def collect_player_intent(
    allow_input: bool,
    main_menu_mode: bool = False,
    character_create_mode: bool = False,
    look_mode: bool = False,
    targeting_mode: bool = False,
    spell_menu_mode: bool = False,
    pickup_menu_mode: bool = False,
    equipment_menu_mode: bool = False,
) -> PlayerIntent | None:
    intent: PlayerIntent | None = None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return PlayerIntent(quit=True)

        if not allow_input or event.type != pygame.KEYDOWN:
            continue

        if (spell_menu_mode or pickup_menu_mode or equipment_menu_mode) and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return PlayerIntent(target_confirm=True)

        if (spell_menu_mode or pickup_menu_mode or equipment_menu_mode) and event.key == pygame.K_ESCAPE:
            return PlayerIntent(target_cancel=True)

        if event.key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
            intent = PlayerIntent(zoom_in=True)
        elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            intent = PlayerIntent(zoom_out=True)

        if main_menu_mode and event.key in (pygame.K_UP, pygame.K_KP8):
            intent = PlayerIntent(target_prev=True)
            continue
        elif main_menu_mode and event.key in (pygame.K_DOWN, pygame.K_KP2):
            intent = PlayerIntent(target_next=True)
            continue
        elif main_menu_mode and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            intent = PlayerIntent(target_confirm=True)
            continue
        elif main_menu_mode and event.key == pygame.K_ESCAPE:
            intent = PlayerIntent(quit=True)
            continue
        elif main_menu_mode:
            continue

        if character_create_mode and event.key in (pygame.K_LEFT, pygame.K_KP4):
            intent = PlayerIntent(menu_left=True)
            continue
        elif character_create_mode and event.key in (pygame.K_RIGHT, pygame.K_KP6):
            intent = PlayerIntent(menu_right=True)
            continue
        elif character_create_mode and event.key in (pygame.K_UP, pygame.K_KP8):
            intent = PlayerIntent(target_prev=True)
            continue
        elif character_create_mode and event.key in (pygame.K_DOWN, pygame.K_KP2):
            intent = PlayerIntent(target_next=True)
            continue
        elif character_create_mode and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            intent = PlayerIntent(target_confirm=True)
            continue
        elif character_create_mode and event.key == pygame.K_ESCAPE:
            intent = PlayerIntent(target_cancel=True)
            continue
        elif character_create_mode:
            continue

        if (spell_menu_mode or pickup_menu_mode or equipment_menu_mode) and event.key == pygame.K_UP:
            intent = PlayerIntent(target_prev=True)
        elif (spell_menu_mode or pickup_menu_mode or equipment_menu_mode) and event.key == pygame.K_DOWN:
            intent = PlayerIntent(target_next=True)
        elif equipment_menu_mode and event.key in (pygame.K_LEFT, pygame.K_KP4):
            intent = PlayerIntent(menu_left=True)
        elif equipment_menu_mode and event.key in (pygame.K_RIGHT, pygame.K_KP6):
            intent = PlayerIntent(menu_right=True)
        elif (spell_menu_mode or equipment_menu_mode) and event.key in (pygame.K_TAB,):
            intent = PlayerIntent(cycle_spell=True)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP8, pygame.K_UP):
            intent = PlayerIntent(dx=0, dy=-1)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP2, pygame.K_DOWN):
            intent = PlayerIntent(dx=0, dy=1)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP4, pygame.K_LEFT):
            intent = PlayerIntent(dx=-1, dy=0)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP6, pygame.K_RIGHT):
            intent = PlayerIntent(dx=1, dy=0)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP7,):
            intent = PlayerIntent(dx=-1, dy=-1)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP9,):
            intent = PlayerIntent(dx=1, dy=-1)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP1,):
            intent = PlayerIntent(dx=-1, dy=1)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_KP3,):
            intent = PlayerIntent(dx=1, dy=1)
        elif not targeting_mode and not look_mode and event.key == pygame.K_PERIOD:
            intent = PlayerIntent(wait=True)
        elif not targeting_mode and not look_mode and event.key in (pygame.K_5, pygame.K_KP5):
            intent = PlayerIntent(wait=True)
        elif not targeting_mode and not look_mode and event.key == pygame.K_g:
            intent = PlayerIntent(open_pickup_menu=True)
        elif not targeting_mode and not look_mode and event.key == pygame.K_e:
            intent = PlayerIntent(open_equipment_menu=True)
        elif not targeting_mode and not look_mode and event.key == pygame.K_l:
            intent = PlayerIntent(open_look_menu=True)
        elif spell_menu_mode and event.key == pygame.K_z:
            intent = PlayerIntent(cycle_spell=True)
        elif event.key == pygame.K_f:
            intent = PlayerIntent(cast_ranged=True)
        elif event.key == pygame.K_z:
            intent = PlayerIntent(open_spell_menu=True)
        elif targeting_mode and event.key in (pygame.K_TAB, pygame.K_KP6, pygame.K_DOWN):
            intent = PlayerIntent(target_next=True)
        elif targeting_mode and event.key in (pygame.K_KP4, pygame.K_UP):
            intent = PlayerIntent(target_prev=True)
        elif targeting_mode and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            intent = PlayerIntent(target_confirm=True)
        elif event.key == pygame.K_ESCAPE:
            intent = PlayerIntent(target_cancel=targeting_mode, quit=not targeting_mode)

    return intent
