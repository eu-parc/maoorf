# Data flow: RH010

Generated from `tests/data/valid/OORF-RH010.json` by `python -m maoorf.dataflow`.
Rectangles are reporting modules, cylinders are File Manifest entries, and red parallelograms are inputs or outputs that do not refer to a File Manifest entry.
Dotted lines are free-text "File Manifest: …" mentions elsewhere in the report.

```mermaid
flowchart LR
  subgraph daprm["Data acquisition and processing (DAPRM)"]
    m0["RNASeqDAPRM #1"]:::module
  end
  subgraph darm["Data analysis (DARM)"]
    m1["DAMDARM #1"]:::module
    m2["BMDDARM #1"]:::module
  end
  f0[("RH010_TERM_TestItem.xlsx")]:::file
  f2[("RH010_RNA-Seq_Counts_per_gene_per_sample_raw.csv")]:::file
  f3[("RH010_RNA-Seq_ProbeManifest.csv")]:::file
  f4[("RH010_RNA-Seq_BioClavis_Service_Report.pdf")]:::file
  f5[("RH010_RNA-Seq_TempO-Seq_Assay_User_Guide.pdf")]:::file
  f6[("RH010_RNA-Seq_SampleQC_removed.txt")]:::file
  f7[("RH010_DAM_RSessionInfoJSON.json")]:::file
  f8[("RH010_DAM_Metadata.txt")]:::file
  f9[("RH010_DAM_Output.txt")]:::file
  f10[("RH010_BMD_BMDinput.txt")]:::file
  f11[("RH010_BMD_BMDoutput.txt")]:::file
  subgraph unused["Not referenced by any module"]
    f1[("RH010_BioIVT_PHH_characteristics.pdf")]:::file
  end
  m0 -->|"output: Raw counts per gene per sample"| f2
  m0 -->|"output: Samples removed in QC"| f6
  m0 -->|"output: Probe manifest (supporting)"| f3
  m0 -->|"output: Sequencing service report (supporting)"| f4
  m0 -->|"output: Assay user guide (supporting)"| f5
  f2 -->|"data: Raw counts"| m1
  f8 -->|"metadata: Sample metadata"| m1
  m1 -->|"output: Differential expression results"| f9
  m1 -->|"output: R session info (supporting)"| f7
  f10 -->|"data: BMD input data"| m2
  f8 -->|"metadata: Sample metadata"| m2
  m2 -->|"output: BMD results"| f11
  m3["SSRM"]:::module
  m4["TERM"]:::module
  m0 -.-|mentions| f8
  m3 -.-|mentions| f8
  m3 -.-|mentions| f0
  m4 -.-|mentions| f8
  m4 -.-|mentions| f0
  classDef module fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef file fill:#fef3c7,stroke:#b45309,color:#78350f
  classDef unresolved fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d,stroke-dasharray:4 3
```
