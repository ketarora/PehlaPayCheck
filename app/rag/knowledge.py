from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeChunk:
    section_reference: str
    source_document: str
    content: str
    applicable_fy: str = "2025-26"


KNOWLEDGE_BASE: tuple[KnowledgeChunk, ...] = (
    KnowledgeChunk(
        section_reference="Section 10(13A), Income Tax Act",
        source_document="Income Tax Act, 1961 — Rule 2A",
        content=(
            "House Rent Allowance (HRA) exemption for salaried employees is the least of: "
            "(a) actual HRA received from the employer; (b) rent paid minus 10% of basic salary; "
            "(c) 50% of basic salary if the employee lives in Delhi, Mumbai, Kolkata, or Chennai, "
            "otherwise 40% of basic salary. Exemption is available only under the old tax regime. "
            "No rent paid means no HRA exemption."
        ),
    ),
    KnowledgeChunk(
        section_reference="Rule 2A, Income Tax Rules",
        source_document="Income Tax Rules, 1962",
        content=(
            "For HRA computation, 'salary' means basic salary and includes dearness allowance "
            "if terms of employment provide that it forms part of retirement benefits, but excludes "
            "other allowances and perquisites. The 10% of salary deduction applies to this basic."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 16(ia), Income Tax Act",
        source_document="Union Budget 2025 — Standard Deduction",
        content=(
            "Standard deduction for salaried individuals: ₹50,000 under the old tax regime and "
            "₹75,000 under the new tax regime for FY 2025-26. This is a flat deduction from "
            "salary income — no proof of expense required."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 80C, Income Tax Act",
        source_document="Chapter VI-A Deductions",
        content=(
            "Section 80C allows deduction up to ₹1,50,000 per financial year for eligible "
            "investments and payments: EPF, PPF, ELSS, life insurance premium, NSC, home loan "
            "principal, tuition fees (two children), and tax-saving FDs. Available only under "
            "the old tax regime."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 80D, Income Tax Act",
        source_document="Chapter VI-A Deductions",
        content=(
            "Section 80D provides deduction for health insurance premiums: up to ₹25,000 for "
            "self and family (₹50,000 if any member is a senior citizen). Additional ₹25,000 "
            "(₹50,000 for senior citizen parents) for parents' coverage. Old regime only."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 87A, Income Tax Act — Old Regime",
        source_document="Finance Act FY 2025-26",
        content=(
            "Under the old tax regime, resident individuals with total taxable income up to "
            "₹5,00,000 receive a rebate of up to ₹12,500, which can reduce tax liability to zero."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 87A, Income Tax Act — New Regime",
        source_document="Union Budget 2025",
        content=(
            "Under the new tax regime for FY 2025-26, resident individuals with taxable income "
            "up to ₹12,00,000 receive a rebate of up to ₹60,000. Combined with the ₹75,000 "
            "standard deduction, gross salary up to approximately ₹12,75,000 can be tax-free. "
            "Marginal relief applies above ₹12 lakh so tax does not exceed income above ₹12 lakh."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 115BAC, Income Tax Act",
        source_document="New Tax Regime Provisions",
        content=(
            "Section 115BAC governs the new tax regime, which is the default from FY 2023-24 "
            "onward. It offers lower slab rates but disallows most Chapter VI-A deductions "
            "including Section 80C, 80D, and HRA exemption. Taxpayers may opt out to the old "
            "regime each year (salaried individuals)."
        ),
    ),
    KnowledgeChunk(
        section_reference="Old Regime Slabs, FY 2025-26",
        source_document="First Schedule, Finance Act",
        content=(
            "Old regime slabs for individuals below 60 years (FY 2025-26): up to ₹2.5 lakh nil, "
            "₹2.5–5 lakh at 5%, ₹5–10 lakh at 20%, above ₹10 lakh at 30%. Health and Education "
            "Cess of 4% applies on tax plus surcharge."
        ),
    ),
    KnowledgeChunk(
        section_reference="New Regime Slabs, FY 2025-26",
        source_document="Union Budget 2025",
        content=(
            "New regime slabs for FY 2025-26: up to ₹4 lakh nil, ₹4–8 lakh at 5%, ₹8–12 lakh "
            "at 10%, ₹12–16 lakh at 15%, ₹16–20 lakh at 20%, ₹20–24 lakh at 25%, above "
            "₹24 lakh at 30%. Same slabs apply regardless of age."
        ),
    ),
    KnowledgeChunk(
        section_reference="Section 10(13A) — Practical Example",
        source_document="PehlaPaycheck Reference",
        content=(
            "If you receive ₹18,000 HRA monthly (₹2,16,000 annually), pay ₹15,000 rent monthly "
            "(₹1,80,000 annually), and earn ₹45,000 basic monthly (₹5,40,000 annually) in a metro "
            "city: compare actual HRA (₹2,16,000), rent minus 10% basic (₹1,26,000), and 50% of "
            "basic (₹2,70,000). The exemption is ₹1,26,000 — the minimum."
        ),
    ),
    KnowledgeChunk(
        section_reference="Old vs New Regime — Decision Framework",
        source_document="PehlaPaycheck Reference",
        content=(
            "Choose the old regime when HRA exemption plus Section 80C/80D and other deductions "
            "exceed the benefit of lower new-regime slabs. Choose the new regime when you have "
            "few deductions and your taxable income falls in lower slabs or qualifies for the "
            "₹12 lakh Section 87A rebate. Always compare exact tax payable — not generic advice."
        ),
    ),
)
