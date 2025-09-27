import json
#引入库
path_point=[(x,2*x) for x in range(0,11)]
#生成y=2x的路径
with open("autopilot_path_points.json","w",encoding="utf-8") as f:
    json.dump(path_point,f,ensure_ascii=False,indent=4)
#将一个python列表转化为JSON格式的字符串
    print("路径点已经保存为autopilot_path_points.json文件")
#自动生成整数路径数据点
with open("autopilot_path_points.json","r",encoding="utf-8") as f:
    path_point=json.load(f)
#从文件对象中读取JSON格式的数据，并将其反序列化成一个Python对象
    print("成功从文件中读取数据")
    print("-"*30)
#打开已经存取数据json文件然后读取
for idx,point in enumerate(path_point,start=1,):
    x,y=point
    print(f"第{idx}个路径点：({x},{y})")
#用循环依次输出路径点
print("-"*30)
print("所有路径点数据：")
print(path_point)