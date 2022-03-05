import json

'''with open('../TesterGUI/parameters.json') as pf:
    parameters = json.load(pf)

print(parameters["cells"][3]["general_results"]["tcxo_cal"]["val2dac"])'''


d = [{'rowLength': 5, 'alphabet': ['Q', 'W', 'I', 'B', 'P', 'A', 'S']}, {'rowLength': 3, 'alphabet': ['S', 'D', 'E', 'U', 'I', 'O', 'L']}]

output = json.dumps(d, indent=4)
import re
print(re.sub(r'",\s+', '", ', output))
