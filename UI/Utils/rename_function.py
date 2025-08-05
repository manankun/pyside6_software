import re


def getUniqueName(name, name_dict, child):
    while name in name_dict:
        nums = re.findall("\d+$", name)
        if len(nums) < 1:
            if child:
                name = name + "_1"
            else:
                name = name.split('.')[0] + "_1." + name.split('.')[1]
        else:
            if child:
                name = re.split("\d+$", name)[0] + "_" + str(int(nums[0]) + 1)
            else:
                name = re.split("\d+$", name)[0].split('.')[0] + "_" + str(int(nums[0]) + 1) + "." + re.split("\d+$", name)[0].split('.')[1]
    return name
