"""Make each embedded video start on the presenter's next click (PowerPoint 'In Click Sequence').

pptxgenjs embeds the video but writes no <p:timing>, so PowerPoint only plays it when the
video itself is clicked. This adds a mainSeq click effect that calls playFrom(0) on it.
Usage: python add_video_timing.py in.pptx out.pptx
"""
import re
import subprocess
import sys
import zipfile

src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)


def duration_ms(name):
    data = zin.read(name)
    tmp = "/tmp/_vid.mp4"
    open(tmp, "wb").write(data)
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tmp])
    return int(float(out) * 1000)


TIMING = (
    '<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
    '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
    '<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
    '<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
    '<p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="clickEffect">'
    '<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
    '<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="{dur}" fill="hold"/>'
    '<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:cmd>'
    '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
    '</p:childTnLst></p:cTn>'
    '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
    '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
    '</p:seq>'
    '<p:video><p:cMediaNode vol="80000"><p:cTn id="7" fill="hold" display="0">'
    '<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>'
    '<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cMediaNode></p:video>'
    '</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
)

zout = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
done = 0
for item in zin.infolist():
    data = zin.read(item.filename)
    m = re.fullmatch(r"ppt/slides/(slide\d+)\.xml", item.filename)
    if m and b"<a:videoFile" in data:
        xml = data.decode("utf-8")
        assert "<p:timing" not in xml
        spid = re.search(r'<p:pic>\s*<p:nvPicPr><p:cNvPr id="(\d+)"[^>]*>(?:(?!</p:nvPicPr>).)*<a:videoFile', xml, re.S).group(1)
        rels = zin.read(f"ppt/slides/_rels/{m.group(1)}.xml.rels").decode()
        media = re.search(r'relationships/video" Target="\.\./media/([^"]+)"', rels).group(1)
        dur = duration_ms("ppt/media/" + media)
        xml = xml.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + TIMING.format(spid=spid, dur=dur), 1)
        data = xml.encode("utf-8")
        done += 1
        print(f"{m.group(1)}: video spid {spid}, {dur} ms")
    # store videos uncompressed (already compressed, and PowerPoint streams them faster)
    ctype = zipfile.ZIP_STORED if item.filename.endswith(".mp4") else zipfile.ZIP_DEFLATED
    zout.writestr(item, data, compress_type=ctype)
zout.close()
print("videos timed:", done)
