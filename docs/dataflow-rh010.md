# Data flow: RH010

Generated from `tests/data/valid/OORF-RH010.json` by `python -m maoorf.dataflow`.
Rectangles are reporting modules, document shapes are File Manifest entries, and red parallelograms are inputs or outputs that do not refer to a File Manifest entry.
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
  f0@{ shape: doc, label: "RH010_TERM_TestItem.xlsx" }
  f2@{ shape: doc, label: "RH010_RNA-Seq_Counts_per_gene_per_sample_raw.csv" }
  f3@{ shape: doc, label: "RH010_RNA-Seq_ProbeManifest.csv" }
  f4@{ shape: doc, label: "RH010_RNA-Seq_BioClavis_Service_Report.pdf" }
  f5@{ shape: doc, label: "RH010_RNA-Seq_TempO-Seq_Assay_User_Guide.pdf" }
  f6@{ shape: doc, label: "RH010_RNA-Seq_SampleQC_removed.txt" }
  f7@{ shape: doc, label: "RH010_DAM_RSessionInfoJSON.json" }
  f8@{ shape: doc, label: "RH010_DAM_Metadata.txt" }
  f9@{ shape: doc, label: "RH010_DAM_Output.txt" }
  f10@{ shape: doc, label: "RH010_BMD_BMDinput.txt" }
  f11@{ shape: doc, label: "RH010_BMD_BMDoutput.txt" }
  subgraph unused["Not referenced by any module"]
    f1@{ shape: doc, label: "RH010_BioIVT_PHH_characteristics.pdf" }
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
  class f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11 file
  classDef module fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef file fill:#fef3c7,stroke:#b45309,color:#78350f
  classDef unresolved fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d,stroke-dasharray:4 3
```
