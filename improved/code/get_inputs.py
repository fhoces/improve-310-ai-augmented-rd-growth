"""Copies the four small files out of the authors' zip without unpacking the 38.7 GB file. python3 code/get_inputs.py <zip> <inputs folder>"""
import sys, os, zipfile
z = zipfile.ZipFile(sys.argv[1]); os.makedirs(sys.argv[2], exist_ok=True)
for n in ["ms_coco_data.csv", "imagenet_data.csv", "imagenet_baseline_data.csv", "ms_coco_baseline_data.csv"]:
    open(os.path.join(sys.argv[2], n), "wb").write(z.read("R&D paper data/" + n))
