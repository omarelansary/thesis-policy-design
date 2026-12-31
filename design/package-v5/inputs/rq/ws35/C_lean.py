import sys, json
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
import ws35_table as T
T.NAME["m7_lean"]="m7_lean"
R=T.read((("runs-ws31",("m7_lean",)),))
json.dump(R,open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/C_lean.json","w"))
print(len(R))
