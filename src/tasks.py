from crewai import Task


class MataraxTyreTasks:
    """
    tasks for the matraxtyres.com content pipeline.
    each task feeds structured output into the next — the chain is:
    research → fitment validation → copywriting → qa review
    """

    def research_tyre_specs(self, agent, tyre_model: str):
        """
        task 1: get the raw technical facts about the tyre.
        the agent must search, not guess. output is always in a structured format
        so the next agent (fitment validator) can parse it cleanly.
        """
        return Task(
            description=(
                f"Research the tyre model: '{tyre_model}' for matraxtyres.com.\n\n"
                "you must find and report the following — if a field cannot be confirmed "
                "from a reliable source, write 'unverified' next to it (never guess):\n\n"
                "1. full tyre size (e.g. 225/45 R17)\n"
                "2. load index and what weight it supports in kg\n"
                "3. speed rating and the corresponding max speed\n"
                "4. tread pattern type (asymmetric / directional / symmetric)\n"
                "5. fuel efficiency rating (EU label grade if available, e.g. C)\n"
                "6. wet grip rating (EU label grade if available, e.g. B)\n"
                "7. rolling noise level in dB (if available)\n"
                "8. sidewall type (standard / reinforced / run-flat)\n"
                "9. manufacturer and country of origin\n"
                "10. 3–5 car models this tyre is commonly fitted to (OEM or aftermarket)\n"
                "11. recommended use case (highway, city, performance, off-road, etc.)\n"
                "12. typical price range in USD at major retailers (rough estimate is fine)\n\n"
                "search sources like the manufacturer's site, tirerack.com, tyre-test.org, "
                "blackcircles.com, or similar professional tyre retailers.\n"
                "do NOT research anything outside the tyre and automotive domain."
            ),
            expected_output=(
                "a structured specification sheet with all 12 fields listed above. "
                "use clear headings and bullet points. flag any unverified fields explicitly. "
                "no marketing language — this is raw technical data only."
            ),
            agent=agent,
        )

    def validate_fitment(self, agent, tyre_model: str):
        """
        task 2: safety-critical step.
        the validator checks that the tyre specs reported by the researcher
        are actually compatible with the vehicles listed. this prevents bad fitment
        advice from going live on the product page.
        """
        return Task(
            description=(
                f"using the specification sheet produced for '{tyre_model}', perform a fitment validation.\n\n"
                "for each car model listed in the specs, verify:\n"
                "1. does the tyre size match the oem or approved aftermarket sizes for that car?\n"
                "2. does the load index meet or exceed the car's per-axle load requirement?\n"
                "3. does the speed rating match or exceed the car's top speed?\n"
                "4. are there any known fitment warnings for this tyre on these cars?\n\n"
                "produce a fitment report with three sections:\n"
                "- ✅ confirmed compatible: [list car models with brief reason]\n"
                "- ⚠️ compatible with notes: [list car models + specific caveat]\n"
                "- ❌ not recommended: [list any cars + why — e.g. load index too low]\n\n"
                "if you cannot confirm fitment for a listed car from reliable sources, "
                "remove it from the list and state why. do not guess fitment compatibility.\n"
                "stay strictly within automotive and tyre fitment scope."
            ),
            expected_output=(
                "a fitment validation report with the three sections (confirmed, with notes, not recommended). "
                "each entry must include a specific technical reason, not a vague statement. "
                "end with a one-line summary: 'validated for X vehicles — safe to publish for these fitments.'"
            ),
            agent=agent,
        )

    def write_product_listing(self, agent, tyre_model: str):
        """
        task 3: the actual product copy for matraxtyres.com.
        uses the spec sheet and fitment report from previous tasks as source material.
        the format is fixed so it can be copy-pasted directly into the product CMS.
        """
        return Task(
            description=(
                f"write the complete product listing for '{tyre_model}' on matraxtyres.com.\n\n"
                "use the tyre specification sheet and fitment validation report from the previous steps "
                "as your only sources of truth — do not add specs that aren't in those reports.\n\n"
                "the listing must follow this exact format:\n\n"
                "**[Tyre Brand + Model Name]**\n"
                "*(tyre size | load index | speed rating | sidewall type)*\n\n"
                "**the pitch (2–3 sentences)** — open with the ONE strongest reason a driver needs this tyre. "
                "speak to a real pain point (e.g. safety in wet conditions, longer tread life, SUV load capacity). "
                "do not open with the tyre name or brand.\n\n"
                "**what makes it stand out:**\n"
                "- 3–4 bullet points, each translating a technical spec into a real-world benefit\n"
                "- format: [spec] → [what it means for the driver]\n"
                "- example: 'load index 103 → supports up to 875kg per tyre, built for fully loaded SUVs'\n\n"
                "**best for:**\n"
                "- list the validated compatible vehicles\n"
                "- list the ideal driving conditions / use case\n\n"
                "**technical specs (quick reference):**\n"
                "- a clean table or bullet list of all key specs\n\n"
                "**find it on matraxtyres.com** — [one-line CTA encouraging them to check availability or get a fitment check]\n\n"
                "tone: confident, knowledgeable, not salesy. like a trusted mechanic, not a used car salesman."
            ),
            expected_output=(
                "the complete product listing in the exact format described above. "
                "every spec must be traceable to the researcher's report. "
                "the copy must be ready to publish on matraxtyres.com with zero edits needed for accuracy."
            ),
            agent=agent,
        )

    def qa_review_and_finalize(self, agent, tyre_model: str):
        """
        task 4: the final gate before output.
        the qa editor checks the copy against the spec sheet and fitment report.
        it's the only agent allowed to rewrite — but must explain every change it makes.
        """
        return Task(
            description=(
                f"perform the final quality assurance review of the product listing for '{tyre_model}'.\n\n"
                "run through this checklist — flag and fix any issues you find:\n\n"
                "accuracy check:\n"
                "- every spec in the copy must exist in the researcher's spec sheet\n"
                "- every vehicle mentioned must appear in the validated fitment list\n"
                "- no spec values have been rounded up or inflated for marketing purposes\n"
                "- no safety-relevant claims are vague (e.g. 'excellent wet grip' is vague — "
                "  the EU wet grip grade or braking distance is specific)\n\n"
                "brand voice check:\n"
                "- tone is consistent: expert, trustworthy, driver-focused\n"
                "- no filler phrases like 'world-class', 'industry-leading', 'amazing'\n"
                "- does it clearly represent matraxtyres.com?\n\n"
                "format check:\n"
                "- all required sections present and in order\n"
                "- specs are readable and scannable\n"
                "- the CTA is clear and mentions matraxtyres.com\n\n"
                "if you find issues: fix them inline and add a brief '[qa fix: reason]' note after the change.\n"
                "if nothing needs fixing, confirm 'qa passed — no changes required.'"
            ),
            expected_output=(
                "the final, publication-ready product listing for matraxtyres.com. "
                "if any qa fixes were made, they are noted inline with '[qa fix: reason]'. "
                "the listing is accurate, safe to publish, and matches the matraxtyres.com brand voice."
            ),
            agent=agent,
        )