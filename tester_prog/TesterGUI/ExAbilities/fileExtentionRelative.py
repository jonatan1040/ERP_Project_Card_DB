import os

script_path = os.path.abspath(__file__) # i.e. /path/to/dir/foobar.py
script_dir = os.path.split(script_path)[0] #i.e. /path/to/dir/
spilted_script = script_dir.split("\\")

abs_file_path = f'{spilted_script[0]}/{spilted_script[1]}/{spilted_script[2]}/{spilted_script[3]}/{spilted_script[4]}/{spilted_script[5]}/TesterGUI/ku_configs.json'
# abs_file_path = os.path.join(script_dir1, rel_path)
print(abs_file_path)

print("Done")


# result : 'C:/Users/Erezp/PycharmProjects/ERP_Project/tester_prog/TesterGUI/TesterGUI/ku_configs.json'
