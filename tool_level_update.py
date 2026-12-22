'''
Command-Line Tool for moving a level from the "Download" folder to "App" folder.
 - The original overwritten Level (i.e. in "App" folder) is automatically back up
 -- If enabled a setting, only 1 backup would be kept per day, with older ones overwritten
 - The new level (i.e. in "Download" folder) is deleted afterwards

USAGE EXAMPLE:
	cd /Users/Jimmy/20-GitHub/StarTools
	clear; python tool_level_update.py i06

'''
import argparse
import logic.common.log_utils as log
import logic.common.file_utils as file_utils

import os
import shutil
from datetime import datetime
import logic.common.backup_utils as backup_utils

#---------------------------------------------------------------------#
#-------------------- [Adjustable Configurations] --------------------#

# File names
file_suffix = ".xml"

# Time syntax of the backup files - Only the bottommost applies
time_syntax = "%Y_%m_%d"      # e.g. "i06-2026_12_22.xml"
time_syntax = "%Y%m%d_%H%M%S" # e.g. "i06-20261222_185012.xml"

# User-based filepaths & app of choice
config_user = {}
config_user["TY"] = {
	"folder_download": "/Users/Jimmy/Desktop",
#	"folder_current":  "/Users/Jimmy/Documents/10 Star Iliad tasks/00-Tiling/10-workspace/levels",
	"folder_current":  file_utils.GetLevelRoot(),
	"folder_backup":   str(backup_utils._GetBackupFolder()),
}
config_user["Quang"] = {
	"folder_download": r"E:\Downloads",
#	"folder_current":  r"C:\Users\qtran\Desktop\PROJECT Whale Nebula\StarIliad\Assets\Graphics",
	"folder_current":  file_utils.GetLevelRoot(),
	"folder_backup":   str(backup_utils._GetBackupFolder()),
}

# Configuraitons
config_delete_after_export = True    # If true, the downloaded tilesheet will be deleted after copying





#------------------------------------------------#
#-------------------- [Main] --------------------#

arg_description = 'Compare 2 tilesheets in the designated filepaths'
arg_help1 = 'Name of the tiled level XML'
arg_help2 = 'Controls the amount of information displayed to screen. 0 = nearly silent, 2 = verbose'



def main():
	# Use argparse to get the filename & other optional arguments from the command line
	parser = argparse.ArgumentParser(description = arg_description)
	parser.add_argument('level_name', type=str, help = arg_help1)
	parser.add_argument('--v', type=int, choices=[0, 1, 2], default=1, help = arg_help2)
	args = parser.parse_args()
	log.SetVerbosityLevel(args.v)

	# Identify the user's system and level filepath
	if file_utils.IsOnTyComputer(): curr_user_config = config_user["TY"]
	else:                           curr_user_config = config_user["Quang"]
	curr_level = args.level_name
	if not curr_level.endswith(file_suffix): curr_level += file_suffix
	folder_download = file_utils.FixFolderPath(curr_user_config["folder_download"])
	folder_current  = file_utils.FixFolderPath(curr_user_config["folder_current"])
	folder_backup   = file_utils.FixFolderPath(curr_user_config["folder_backup"])
	lvl_path_dl = folder_download + curr_level
	lvl_path_pj = folder_current  + curr_level
	log.Must(f"  Backing up \"{curr_level}\"...")
	log.Info(f"    {lvl_path_dl}")
	log.Info(f"    {lvl_path_pj}")
	log.Must("")

    # Error-check in case file does not exist
	if not os.path.exists(lvl_path_dl): log.Must(f"[ERROR] Downloaded Level not found at \"{lvl_path_dl}\"\n"); return

	# Step 1 - Check if file already exists in target directory, save to Backup folder if yes
	if os.path.exists(lvl_path_pj):
		log.Must(f"  Overwriting...");

		# Get the backup filepath
		date_str = datetime.now().strftime(time_syntax)
		lvl_path_bu   = f"{folder_backup}{args.level_name}-{date_str}{file_suffix}"
		log.Must(f"   Backing up to Python folder at \"{lvl_path_bu}\"")

		# Notify user if is overwritting an existing backup
		if os.path.exists(lvl_path_bu): log.Must(f"    [WARNING] Backup already exists. Overwritting a backup...");
		shutil.copy(lvl_path_pj, lvl_path_bu)

	# Step 2 - Copy / Overwrite from Download folder
	log.Must("")
	log.Must(f"   Copying from Download folder to Project folder...")
	shutil.copy(lvl_path_dl, lvl_path_pj)

	# Step 3 - Remove from Download folder
	if not config_delete_after_export: log.Must(""); return
	log.Must(f"    Deleting the relocated level in Download folder...")
	os.remove(lvl_path_dl)
	log.Must("")





#--------------------------------------------------#

main()










# End of File