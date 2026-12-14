"""All spans on the native 60 Hz clock. Hard cuts are made outside the move."""
editorial=[
(656,935,'空中接力','掌心离果，镜头绕过果梗，另一只手接住'),
(1008,1146,'飞行展开','由唇边拉远至侧面全身'),
(1213,1397,'转弯','穿过星尾，视点从侧面移至身后'),
(1501,1818,'果核与裙摆','指尖松开，果核下落，裙身逐渐展开'),
(2093,2260,'指尖换景','手腕在放大的画面中连接两人'),
(2405,2766,'瓷片与旋舞','杯子坠落，碎片两端延伸，俯视转至侧面'),
(2900,3104,'飞光与翼尖','跟随离手的亮点，横向展开双翼'),
(3372,3548,'弧光','沿弧面越过明暗分界，切入庭院'),
(3650,3992,'树下双人','后退绕树，穿过两人之间，再向扇面推进'),
(4081,4556,'花瓣成舟','追随花瓣，船体展开，绕过船首沿舷升起'),
(4627,4788,'船头与分界','船头的曲线推近成黑白分界'),
(4961,5198,'笏板与人影','跟随翻转，衣裙从顶端展开'),
(5429,5643,'掌中火','火焰升起，手掌换位，第二个人转入'),
(5644,6002,'双人与月面','相向旋转，合掌，圆月接住画面'),
(6175,6413,'月台横移','镜头沿月台越过前后两人'),
(6521,6872,'指尖与合奏','从指尖推向月面，乐手分拍入场'),
(6873,7392,'前后接力','从提琴移到小号和琴键，向纵深推进'),
(7393,7721,'四叶','横向光束，向前挥臂，四片叶子分开飘落'),
(7722,8074,'穿过庭院','越过扫帚和裙摆，视角转向另一位人物'),
(8280,8550,'眼中的世界','双人向中心收合，眼睑打开，镜头进入瞳孔'),
(8690,8956,'折扇','扇面合拢，沿扇骨转入背影'),
(9055,9422,'双人与翅膀','从撩发转向两侧身影，身影之间展开双翼'),
(9496,9754,'笔与角','笔尖离手旋转，对齐额前的角'),
(9861,10225,'最后一滴','摇晃，挂壁，断开，镜头跟随空中的一滴'),
(10330,10545,'掌中人偶','从手中落下，放大，落地起跑'),
(10593,10960,'伸手与花雨','伸手，掠过镜头，俯冲，水花散成花瓣'),
(10961,11395,'花雨与伞','花瓣让出人影，绕过伞面，沿手臂换景'),
(11396,11674,'绕肩','从背后移向侧面，露出帽檐下的脸'),
(11675,12092,'水冠与灵梦','沿弧线追随落珠，水冠上升，身影逐渐清晰'),
(12148,12370,'镜像','推过肩头，拉开到上下相对的两人'),
(12413,12867,'两仪','手臂接近，旋转合拢，圆点接回飞行'),
(12868,13007,'苹果归来','飞行掠过画面，苹果入手，拉回起点')]
# Keep the 138 BPM pulse through non-consecutive cuts. Move the two
# handles by at most half a beat, omitting even numbers of beats.
segments=[list(row) for row in editorial]
for left,right in zip(segments,segments[1:]):
    gap=right[0]-left[1]-1
    if gap<=0:continue
    omit=round(round(gap*138/7200)*7200/138)
    left[1]+=round((gap-omit)/2)
    right[0]=left[1]+1+omit
def timeline():
    total=0
    for i,(a,b,name,note) in enumerate(segments):
        assert 1<=a<b<=13146 and (not i or segments[i-1][1]<a)
        yield dict(actor=name,first=a,last=b,offset=total,source='studio',left='成片',right='分色空间视角',note=note)
        total+=b-a+1
frames={k for r in timeline() for k in range(r['first'],r['last']+1)}
if __name__=='__main__':
    import json,pathlib
    pathlib.Path('notes/proof.json').write_text(json.dumps(list(timeline()),ensure_ascii=False,indent=2))
    print('segments',len(segments),'frames',len(frames),'sec',len(frames)/60)
