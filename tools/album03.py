"""Assemble an offline field book from unedited Godot screenshots and the exact film.
Read-only inputs are the delivered film directory, extended QA frames, a pair
of matched art revisions, and the crew close-ups. No network or player files.
"""
from pathlib import Path
import argparse
import json
import re
import shutil
import struct
import zipfile

ROOT=Path(__file__).resolve().parents[1]
ENTRY='白榆湾·营建档案.html'
MOVIE='天幕-白榆湾营建.mp4'
SIGNATURE=b'\x89PNG\r\n\x1a\n'
STILLS='实机对照'

def dimensions(p):
    with p.open('rb') as stream:
        data=stream.read(24)
    if data[:8]!=SIGNATURE or data[12:16]!=b'IHDR':
        raise ValueError(f'Invalid capture {p}')
    return struct.unpack('>II',data[16:24])

def build(args):
    target=args.out
    members=set()
    def install(source,dest):
        to=target/dest
        assert Path(dest).is_relative_to('.') and '..' not in Path(dest).parts
        to.parent.mkdir(exist_ok=True,parents=True)
        if source.resolve()!=to.resolve():
            shutil.copy2(source,to)
        if to.suffix=='.png':dimensions(to)
        members.add(str(dest))
        return str(dest)

    def image(source,dest):
        return install(source,STILLS+'/'+dest+'.png')

    for stem,licence in [('NorthDial','Cinzel-OFL'),('NorthPost','Zhuque-LICENSE')]:
        install(ROOT/'art/fonts'/(stem+'.ttf'),STILLS+'/排印/'+stem+'.ttf')
        install(ROOT/'art/licenses'/(licence+'.txt'),STILLS+'/排印/'+licence+'.txt')
    film=args.film
    cuts=re.findall(r'\[CHAPTER\]\nTIMEBASE=1/30\nSTART=(\d+)\nEND=\d+\ntitle=([^\n]+)',
                    (film/'parcels.ffmeta').read_text(encoding='utf8'))
    assert len(cuts)==9 and int(cuts[0][0])==0
    movie=install(film/'parcels.mp4',MOVIE)
    chapters=[[int(time)/30,label] for time,label in cuts]
    story=[
        ('01_land','1-春日林地','踏勘','四月初','原地  ·  西台 I、II','将营建练习切到接管，等到四月。老街与山路之间是一片林地。打开营建图才会看见地界。'),
        ('02_trial','2-连片试排','试排','四月初','估价  ·  16 → 14 镑','从 I 拖到 II。两处住宅合用一段支路，省下 2 镑。试排时树木暂时隐去，取消草案便恢复。'),
        ('03_paid','3-签发投资','签发','四月初','国库  ·  176 → 162 镑','两处写在同一张订单上。签发后国库付清 14 镑，地方营建金仍有 12 镑。'),
        ('04_earth','4-现场清理','开槽','四月','土方  ·  开挖与夯实','清理树丛、开出路口、搭好槽板。两边的灰桶和备料架错开布置。工期内还没有新增住房。'),
        ('05_frame','5-砌筑搭架','砌筑','五月初','进度  ·  余 1 个月','砖墙升到窗台，门前追加跳板与吊架。工人手上的工具和身上的影子随动作移动。'),
        ('11_truss','9-上梁','上梁','五月中','木作  ·  屋架成形','按日推进到第二个月中旬，可见梁架和搁栅。若用 N 跳过整月，会直接看到下月的工序。'),
        ('06_build','6-工地回访','回访','五月中','合同  ·  两处同时交付','在营建图里查进度。已付合同继续履行，停工时会留下架子，复通后接着建。'),
        ('07_home','7-交付入住','交付','六月初','迁居  ·  100 人','月末交付增加 480 个居住名额。首批 100 人从灯港搬来，白榆湾常住居民从 300 增至 400。'),
        ('08_houses','8-西台街景','新居','六月初','街景  ·  西台 I、II','开工前的小径还在上坡。门前已铺上石板，排水沟、栏杆和旧河堤连在一起。可以拖动分界线，与四月的林地对照。')]
    sheets=[]
    for k,d,name,season,tally,desc in story:
        img=image(film/'stills'/(k+'.png'),'白榆湾实单/'+d)
        assert dimensions(target/img)==(1920,1200)
        sheets.append([name,img,season,tally,desc])
    hands=[]
    for key,dest,title,desc in [
        ('street','三道工序','同街三处','为检查衔接，在白榆湾并排展示开槽、砌筑、上梁三个阶段。各处进度在这个镜头中单独设定。'),
        ('spade_detail','夯土','挖土与夯实','铁铲和木夯都有两处握点。工人一脚前踏，后腿支撑，碎土从铲口抛向一侧。'),
        ('mortar_detail','抹灰','砖匠与灰板','砖匠在后窗台抹灰，前墙木工从外侧脚手架落锤。'),
        ('joinery_detail','横锯','上梁之前','靠街的木工在料架上往复横锯，另一人沿上层跳板固定梁端。'),
        ('paused','停工','等候来料','居中的地块供应中断。施工人员撤离，已经搭好的砖墙与脚手架留在原处。')]:
        hands.append([dest,image(args.crew/(key+'.png'),'工地细节/'+dest),'营建局近摄',title,desc])
    matters=[]
    for folder,key,dest,label,title,desc in [
        ('survey-1440x900','trial','营建/营建台·野外','测绘桌','投资与规划','右下方可选择由国库支付，或将用途交给地方。选择不会改变整座城的授权。'),
        ('survey-1280x800','trial','营建/营建台·机舱','机舱','小窗口与大字','同一份报价，机械调度台，1280 × 800 窗口，文字放大到 130%。'),
        ('survey-1280x800','manual','营建/营建手册','手册','现场翻阅','在营建图内按 F1。翻看时暂停日历，合上书页可继续原来的笔画。'),
        ('weather_desk-1440x900','instrument-48','营建/河务局','河务局','迟春 · 48','越冬观测是单独的一份练习。近郊与远郊的管线长度影响严寒时的供热。'),
        ('weather_desk-1440x900','far','营建/河务局·试排','远郊','按管线选址','同样一笔钱，房子建在锅炉附近，还是沿西台向外延伸。按 H 回看供暖和河冰。'),
        ('letters-1440x900','hope','希望','希望','迁居与救济','从国家账簿翻到「希望」，回看过往的迁入、断供、救济和通路恢复。')]:
        matters.append([label,image(args.shots/folder/(key+'.png'),dest),'调度台',title,desc])
    changes=[]
    for board,before,after,lists in [
        (args.bench,'old1','new1',[
            ('bank','林缘','白榆湾 · 西台','夏季河堤以北。旧版与新版使用相同的机位、月份、时段和货运负荷。'),
            ('ice','封河','白榆湾 · 黎明','核对冬季可见范围、雪地、结冰的渡口与老街的晨灯。'),
            ('lamps','灯港','中央车站','保留原有车站和旧城区，留意建筑近旁的道路与新街区之间的自然过渡。')]),
        (args.detail,'pre','blinds',[
            ('trail','车辙','驿道 · 草边','车辙时深时浅，路边加入低矮野草。道路走向和车马轨迹相同。'),
            ('homes','街屋','白日 · 临街窗','卷帘、帘布与窗棂前后分层，面向街道的窗户反射日光。'),
            ('dusk','暮色','秋暮 · 点灯','檐下留少量地面反光。帘子遮住一部分室内灯光，不同人家的亮度各有差别。')])]:
        for name,label,title,desc in lists:
            a=image(board/before/(name+'.png'),'复拍/'+name+'-a')
            b=image(board/after/(name+'.png'),'复拍/'+name+'-b')
            assert dimensions(target/a)==dimensions(target/b)
            tags=['精修版 0.2','0.3.0'] if board==args.bench else ['本轮调整前','本轮调整后']
            changes.append([label,b,'固定镜头',title,desc,a,tags])
    deck={'story':sheets,'hands':hands,'matters':matters,'changes':changes,'chapters':chapters,'film':movie}
    html=Path(__file__).with_name("album03.html").read_text(encoding='utf8')
    assert html.count('/*FOLIO*/')==1
    (target/ENTRY).write_text(html.replace('/*FOLIO*/',json.dumps(deck,ensure_ascii=False)),encoding='utf8')
    members.add(ENTRY)
    if args.zip:
        book=target/'天幕-白榆湾实机图册.zip'
        with zipfile.ZipFile(book,'w',compression=zipfile.ZIP_STORED) as handle:
            for name in sorted(members):handle.write(target/name,'白榆湾实机图册/'+name)
        with zipfile.ZipFile(book,'r') as handle:
            assert handle.testzip() is None and len(handle.namelist())==len(members)
    print(f'FOLIO {len(members)} files, {len(cuts)} indexed chapters, {len(sheets)} stages')
    print(target/ENTRY)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('film','crew','bench','detail','shots','out'):
        cli.add_argument('--'+key,type=Path,required=True)
    cli.add_argument('--zip',action='store_true')
    build(cli.parse_args())
