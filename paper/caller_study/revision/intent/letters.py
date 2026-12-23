"""Draft one-page letters, without claiming signatures or external authorization."""
from datetime import datetime,timezone
from pathlib import Path
from docx.shared import Pt,Inches,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align

from ...manuscript import typeset
from .manuscript import OUTPUT,HERE,Study,STAT,one,rows,count,interval,num
from .stats import check

CONTACT=("Before signing, insert the approved name, institution and contact address. Confirm the byline, "
         "all authors’ approval, data release, prior circulation and any competing interests.")
PLOS_NOTE=(" Confirm prior contact with PLOS and identify any opposed reviewers. Verify that the proposed "
           "Academic Editor is available and free of conflicts. Remove this note before submission.")
VECTOR_NOTE=(" Confirm that the work is available for exclusive consideration and that any earlier versions "
             "are properly disclosed. Remove this note before submission.")

def paragraphs(st,which,title):
    evidence=one(st.transitions,arm="posterior",axis="row",scope="all",profile="panel")
    switched=count(evidence["switched"])
    total=count(evidence["valid"])
    missed=count(evidence["masked"])
    again=one(rows(st.d,"repeat_overview"),profile="panel",arm="posterior",axis="row")
    original=sum(int(again[k]) for k in ("same_direction","opposite","original_only"))
    repeat=(f"On the prespecified subset, {again['same_direction']} of {original} switches recurred in the same direction. ")
    history=("An earlier public draft on release changes motivated the question. The submitted version "
       "adds a new experiment on 30 libraries, a reanalysis of recorded responses and a separate study of "
       "expectations in public tests. The registration at https://doi.org/10.17605/OSF.IO/XQ6EU covers "
       "the library experiment. We describe the Rnj-1 loading adjustment and give the bounds without it.")
    data=("The supporting files provide the ordered inputs, recorded decisions, execution results and software "
          "to recalculate the estimates without running a model. The Methods describe the use of AI tools in the research and writing.")
    findings=st.coverage()
    if which=="PLOS_ONE":
        return ["Dear Editors,",
           f"Please consider “{title}” as a Research Article for PLOS ONE.",
           "Two candidate changes can pass a test and still disagree about what a program should do. "
           "Work on order effects asks whether equivalent presentations change a choice. "
           "Work on test adequacy asks which faults a test suite can miss. We connect the two by following "
           "each choice through a specific Python client to the value its caller receives.",
           "Our primary question was whether disclosing how reliably an example reflected a request would "
           "reduce disagreement with an explicit reference call. "+findings,
           f"In a separate paired comparison, rearranging the two stated probabilities changed the selected file in {switched} of {total} valid pairs. "
           f"In {missed} of those switches both files passed the check and differed on other inputs. "+repeat+"In one TOML example, the choice determined whether three strings from an external test suite lost a carriage return. These cases show a possible consequence, with no estimate of failure rates in deployment.",
           history,data,
           "We suggest Sumeet Kaur Sehra as Academic Editor, subject to availability and conflict checks, given the overlap with machine learning and software engineering.",
           "Sincerely,","The corresponding author"]
    if which!="Vector":
        raise ValueError(which)
    return ["Dear Editors of Vector,",
        f"Please consider “{title}” as an Original Research Paper for Vector: The Journal of Engineering.",
        "A maintainer must decide which behavior to preserve when a dependency changes. A test may accept either "
        "of two defaults, even when a receiver depends on the difference. We link an assistant’s choice of file "
        "to measured behavior on inputs hidden from the assistant.",
        "We examined whether giving the models the reliability of one recorded example helped them choose a default. "
        +findings,
        f"Reordering two probability statements changed the selected file in {switched} of {total} valid pairs. "+repeat+
        "For one TOML client both files passed the same check. On 236 additional strings from an external test suite, "
        "one file preserved all characters. The other lost a carriage return in three strings. Both parsers agreed.",
        "This case suggests a practical check when evaluating proposed edits. Run both versions on an input that separates "
        "the settings, then compare the value recovered by the intended receiver against the caller’s requirement. "
        "The same textual change may be immaterial to a different receiver.",
        history,data,"Sincerely,","The corresponding author"]

def write(st,article,out):
    title=article.splitlines()[0][2:]
    for name,label,note in (("Vector","Vector",VECTOR_NOTE),("PLOS_ONE","PLOS ONE",PLOS_NOTE)):
        blocks=paragraphs(st,name,title)
        doc=typeset.setup(True)
        doc.core_properties.created=doc.core_properties.modified=datetime(2026,12,22,tzinfo=timezone.utc)
        doc.core_properties.title="Cover letter for "+label
        doc.core_properties.subject=title
        header=doc.sections[0].header.paragraphs[0]
        header.runs[0].text="Cover letter    /    "+label
        header.runs[-1].text="Draft for author review"
        doc.sections[0].footer.paragraphs[0].clear()
        base=doc.styles["Normal"]
        base.font.size=Pt(11.5)
        base.paragraph_format.space_after=Pt(8.5)
        base.paragraph_format.line_spacing=1.1
        for s in blocks:
            doc.add_paragraph(s)
        p=doc.add_paragraph(style="Running")
        p.paragraph_format.space_before=Pt(9)
        p.add_run("Author check. ").bold=True
        p.add_run(CONTACT+note)
        for run in p.runs:
            run.font.color.rgb=RGBColor.from_string("72411F")
        dest=out/name/"Cover_letter.docx"
        typeset.write(doc,dest)
        print(label,len(" ".join(blocks).split()),"words")

if __name__=="__main__":
    from argparse import ArgumentParser
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--preview",type=Path)
    a=ap.parse_args()
    if a.preview:
        write(Study(a.preview),(a.preview/"article-preview.md").read_text(),a.preview)
    else:
        write(Study(),(HERE/"article.md").read_text(),OUTPUT)
