""" Command-Line Interface Tool to rebuild all the Nav Bars in our menu xmls
    
    USAGE EXAMPLE: "python tool_rebuild_menu_navbar"
    
    Video Memo to self. View for Maintenance:
    Part 1: https://trello.com/1/cards/6a57cc107630a528f5077009/attachments/6b36c144fe4e8d975c277ad7/download/2026-12-32_Menu_Nav_Bar_maintenance.mp4
    Part 2: https://trello.com/1/cards/6a57cc107630a528f5077009/attachments/6b36c2eb5a91585e43cb1c1f/download/2026-12-32_Menu_Nav_Bar_maintenance_-_pt2.mp4
"""
import random
import logic.common.level_playdo as play
import logic.common.file_utils as file_utils

'''
The below array 'menu_build_specifications' describes how the nav bar will be built. Explanation of each arg:
    1. the name of the xml file. This will configure the neighbors, button actions, and auto-decide the "_id" of the NAV button
    2. the MenuButtonLogic.DOUBLE_ART enum value. This specifies which art will be used for the nav button
'''
menu_build_specifications = [
    ("menu_contacts.xml", "CONTACTS_IMG"),
    ("menu_bestiary.xml", "BESTIARY_IMG"),
    ("menu_map.xml", "MAP_IMG"),
    ("menu_spells.xml", "SPELLS_IMG"),
    ("menu_chips.xml", "CHIPS_IMG"),
    ("menu_settings.xml", "SETTINGS_IMG"),
    #("menu_test_status.xml", "QUESTS_IMG"),
]

SPACE_bw_NAV_BUTTONS = 8 # Nav Buttons will be arranged in the center - this determines how much empty space is bw each one
NAV_BUTTON_WIDTH = 16
DISTANCE_FROM_TOP = 32
HIGHLIGHT_OFFSET = 4 # In the navigation buttons, this determines the offset rise in whichever one is active

def _AddLRShoulderButtons(playdo, object_grp, left_neighbor, right_neighbor):
    '''This adds the top-left and top-right menu scroll buttons'''
    left_neighbor = left_neighbor.removesuffix(".xml")
    right_neighbor = right_neighbor.removesuffix(".xml")
    
    # Add the LEFT ARROW graphic
    playdo.AddRectangleObj(
        object_name = "arrow_L_img", object_type = "MENU_IMAGE",
        x = 16, y = DISTANCE_FROM_TOP, width = 32, height = 16,
        properties = [("_art", "ARROW"), ("_id", "arrow_left"), ("angle", "180"), ("color", "ffffff"), ("override_dismiss_dir", "NONE"), ("override_entry_dir", "NONE")],
        object_group=object_grp)
    
    # Add the RIGHT ARROW graphic    
    playdo.AddRectangleObj(
        object_name = "arrow_R_img", object_type = "MENU_IMAGE",
        x = 432, y = DISTANCE_FROM_TOP, width = 32, height = 16,
        properties = [("_art", "ARROW"), ("_id", "arrow_right"), ("color", "ffffff"), ("override_dismiss_dir", "NONE"), ("override_entry_dir", "NONE")],
        object_group=object_grp)
        
    # Add the LEFT ARROW button
    menu_left_action = "dismiss_menu,RIGHT|open_menu," + left_neighbor + ",LEFT,default_start"
    playdo.AddRectangleObj(
        object_name = "MenuLeftButton", object_type = "MENU_BUTTON",
        x = 25, y = DISTANCE_FROM_TOP + 1, width = 18, height = 14,
        properties = [("_id", "menu_left_id"), ("_text", "*L"), ("action", menu_left_action), ("border", "MINIMAL"), ("disallow_dpad", ""),
            ("override_dismiss_dir", "NONE"), ("override_entry_dir", "NONE"), ("sfx_on_press", "sfx_menu_scroll_left")],
        object_group=object_grp)
        
    # Add the RIGHT ARROW button
    menu_right_action = "dismiss_menu,LEFT|open_menu," + right_neighbor + ",RIGHT,default_start"
    playdo.AddRectangleObj(
        object_name = "MenuRightButton", object_type = "MENU_BUTTON",
        x = 437, y = DISTANCE_FROM_TOP + 1, width = 18, height = 14,
        properties = [("_id", "menu_right_id"), ("_text", "*R"), ("action", menu_right_action), ("border", "MINIMAL"), ("disallow_dpad", ""),
            ("override_dismiss_dir", "NONE"), ("override_entry_dir", "NONE"), ("sfx_on_press", "sfx_menu_scroll_right")],
        object_group=object_grp)
    
    
def _AddNavButtons(playdo, object_grp, curr_index):
    '''This adds a series of navigation buttons in the top-center row'''
    num_nav_btns = len(menu_build_specifications)
    num_spaces_between = num_nav_btns - 1
    offset_from_spaces = num_spaces_between * SPACE_bw_NAV_BUTTONS / 2
    offset_from_buttons = num_nav_btns * NAV_BUTTON_WIDTH / 2
    # Note: Screen is 480 pixels across, so 240 is the center
    leftmost_x_position = 240 - offset_from_buttons - offset_from_spaces 
    
    # Add a navigation button for each menu
    for i, menu_args in enumerate(menu_build_specifications):
        nav_btn_name = menu_args[0].removesuffix(".xml").removeprefix("menu_").lower()
        nav_btn_id = "nav_" + nav_btn_name
        button_position_x = leftmost_x_position + i * (SPACE_bw_NAV_BUTTONS + NAV_BUTTON_WIDTH)
        
        # Calculate the parameters for the button
        menu_to_open = menu_args[0].removesuffix(".xml")
        dismiss_direction = "RIGHT" if i < curr_index else "LEFT"
        open_menu_direction = "LEFT" if i < curr_index else "RIGHT"
        button_action = "" if curr_index == i else f"dismiss_menu,{dismiss_direction}|open_menu,{menu_to_open},{open_menu_direction},default_start"
        offset_y = HIGHLIGHT_OFFSET if curr_index == i else 0
        
        nav_btn_properties = [("_double", menu_args[1]), ("_id", nav_btn_id), ("action", button_action), ("disallow_dpad", "")]
        
        if (curr_index == i):
            _AddHighlighterImage(playdo, button_position_x, object_grp)
            nav_btn_properties.append(("_double_flipped", "")) # this flips the art icon, making it look hovered over when that menu is active
            
        playdo.AddRectangleObj(
            object_name=nav_btn_name,
            object_type="MENU_BUTTON",
            x=button_position_x, y = DISTANCE_FROM_TOP - offset_y, # NOTE: We do a little offset so that the highlighted one will rise & thus animate
            width=16, height=16,
            properties=nav_btn_properties,
            object_group=object_grp)


def _AddHighlighterImage(playdo, pos_x, object_grp):
    '''This adds the highlighter icon that sits behind the currently active navigation button.'''
    playdo.AddRectangleObj(
        object_name="highlight_pic",
        object_type="MENU_IMAGE",
        x=pos_x, y = DISTANCE_FROM_TOP - HIGHLIGHT_OFFSET, # Note: We do a little offset so that the highlighted one will rise & thus animate
        width=16, height=16,
        properties=[("_art", "WHITE_BLOCK"), ("_id", "highlighter_block"), ("color", "ffffff/0.25"), ("angle", "45")],
        object_group=object_grp)
        
def _AddNavBarBackground(playdo, object_grp):
    '''This adds the navigation bar graphic that sits behind the row of navigation buttons'''
    playdo.AddRectangleObj(
        object_name="...",
        object_type="MENU_IMAGE",
        x = 0, y = DISTANCE_FROM_TOP, width = 480, height = 16,
        properties=[("_art", "NAV_BAR_BG"), ("_id", "nav_bar_img"), ("_sort", "-99"), ("color", "00FFFF/0.35")],
        object_group=object_grp)
        
def _AddTitleAndTitleBG(playdo, xml_file_name, object_grp):
    '''This adds the navigation bar graphic that sits behind the row of navigation buttons'''
    # Add Title Text
    title = xml_file_name.removesuffix(".xml").removeprefix("menu_").upper()
    playdo.AddRectangleObj(
        object_name="title",
        object_type="MENU_TEXT",
        x = 287, y = 4, width = 172, height = 24,
        properties=[("_text", f"*<i><b><size=15>{title}</size></b></i>"), ("align", "Right")],
        object_group=object_grp)
        
    # Add Title Text BG
    playdo.AddRectangleObj(
        object_name="...",
        object_type="MENU_IMAGE",
        x = 275, y = 9, width = 237, height = 16,
        properties=[("_art", "NAV_BAR_BG"), ("_sort", "-99"), ("color", "000000/0.35"), ("scale", "0.5~1.25")],
        object_group=object_grp)
        

def _ExceptionalCase_AddTagsToMapLnRButtons(playdo):
    '''The MenuLeftButton & MenuRightButton on the map sometimes need to be deactivated - like when the
       map marks sub-menu is active. So this function exists to add 'filtering' tags to those buttons'''
    left_menu_button = playdo.GetAllObjectsWithName("MenuLeftButton")[0]
    right_menu_button = playdo.GetAllObjectsWithName("MenuRightButton")[0]
    play.AddPropertiesToObject(left_menu_button, {'_tag': 'map_standard'})
    play.AddPropertiesToObject(right_menu_button, {'_tag': 'map_standard'})

# MAIN CODE execution
def main():
    for index, menu_args in enumerate(menu_build_specifications):
        # Use a playdo to read/process the XML
        menu_args_count = len(menu_build_specifications)
        playdo = play.LevelPlayDo(file_utils.GetFullLevelPath(menu_args[0]))
        object_grp = playdo.GetObjectGroup("objects_nav_bar")

        # Add the Shoulder Buttons
        left_neighbor = menu_build_specifications[(index - 1) % menu_args_count][0]
        right_neighbor = menu_build_specifications[(index + 1) % menu_args_count][0]
        _AddLRShoulderButtons(playdo, object_grp, left_neighbor, right_neighbor)
        
        # Add the Nav Bar and Buttons
        _AddNavBarBackground(playdo, object_grp)
        _AddNavButtons(playdo, object_grp, index)
        
        # Add the Title Bar and Buttons
        _AddTitleAndTitleBG(playdo, menu_args[0], object_grp)
        
        # Handle Exceptional Cases
        if (menu_args[0] == "menu_map.xml"):
            _ExceptionalCase_AddTagsToMapLnRButtons(playdo)
        
        playdo.Write()


main()