#!/usr/bin/env python3
import os
import sys
from rdflib import Graph, URIRef, Literal
import json
from urllib.parse import urlparse

def get_local_name(uri):
    """从URI中提取本地名（去除命名空间前缀）"""
    if isinstance(uri, URIRef):
        uri_str = str(uri)
        # 优先处理#分隔的命名空间
        if '#' in uri_str:
            return uri_str.rsplit('#', 1)[1]
        # 处理/分隔的命名空间
        elif '/' in uri_str:
            return uri_str.rsplit('/', 1)[1]
        return uri_str
    return str(uri)

def rdf_to_triplets(rdf_path):
    """将RDF文件转换为指定格式的JSON三元组列表"""
    print(f"🔍 正在加载RDF文件: {os.path.basename(rdf_path)}")
    g = Graph()
    
    # 尝试多种RDF格式（Turtle, RDF/XML, N3等）
    try:
        g.parse(rdf_path, format='turtle')
        print("✅ 识别为Turtle格式")
    except:
        try:
            g.parse(rdf_path, format='xml')
            print("✅ 识别为RDF/XML格式")
        except:
            try:
                g.parse(rdf_path, format='n3')
                print("✅ 识别为N3格式")
            except Exception as e:
                print(f"❌ 无法识别RDF格式: {str(e)}")
                sys.exit(1)
    
    triplets = []
    print(f"📊 正在处理 {len(g)} 个三元组...")
    
    for s, p, o in g:
        # 提取头实体（subject）
        head = get_local_name(s)
        # 关系（predicate）
        relation = get_local_name(p)
        # 尾实体（object）- 区分URI和字面量
        if isinstance(o, URIRef):
            tail = get_local_name(o)
        elif isinstance(o, Literal):
            tail = str(o)
        else:
            tail = str(o)
        
        # 跳过无效三元组（如空值）
        if not head or not relation or not tail:
            continue
            
        triplets.append({
            "head": head,
            "relation": relation,
            "tail": tail
        })
    
    print(f"✅ 转换完成! 共生成 {len(triplets)} 条三元组")
    return triplets

if __name__ == "__main__":
    # 验证文件路径
    rdf_path = "/Users/wency/Library/CloudStorage/OneDrive-Personal/归档/paper/毕业论文/数据/随机对照试验知识图谱数据导出/随机对照试验知识图谱.rdf"
    
    if not os.path.exists(rdf_path):
        print(f"❌ 文件不存在: {rdf_path}")
        print("💡 请检查路径是否正确（注意：OneDrive路径需要确认是否同步完成）")
        sys.exit(1)
    
    # 执行转换
    triplets = rdf_to_triplets(rdf_path)
    
    # 保存结果
    output_path = os.path.splitext(rdf_path)[0] + "_triplets.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(triplets, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 结果已保存至: {os.path.abspath(output_path)}")
    print(f"💡 文件大小: {os.path.getsize(output_path)/1024/1024:.2f} MB")
    print(f"💡 建议用以下命令查看前5条: head -n 10 {output_path}")