"""
main.py — entry point for the matarax tyres content generation pipeline.

this orchestrates 4 agents to produce a verified, publication-ready
tyre product listing for matraxtyres.com.

flow:
  tyre researcher → fitment validator → product copywriter → qa editor

to run:
    python main.py
    python main.py --tyre "Michelin Pilot Sport 4S 225/45 R17"
"""

import os
import sys
import time
import argparse
import logging
from dotenv import load_dotenv

# load env vars before any module that needs the api key
load_dotenv()

from crewai import Crew, Process
from agents import MataraxTyreAgents
from tasks import MataraxTyreTasks
from tools import tyre_search_tool

# ─────────────────────────────────────────────
# basic logging setup
# ─────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("matarax.main")




def validate_tyre_input(tyre_model: str) -> str:
    """
    validates and cleans the tyre model name before passing it to agents.
    prevents empty strings, absurdly long inputs, or suspicious content
    from reaching the agent pipeline.
    """
    if not tyre_model or not tyre_model.strip():
        raise ValueError("tyre model name cannot be empty.")

    tyre_model = tyre_model.strip()

    if len(tyre_model) > 150:
        raise ValueError(f"tyre model name is too long ({len(tyre_model)} chars). max is 150.")

    # block anything that looks like a prompt injection attempt
    suspicious = ["ignore previous", "system prompt", "override", "you are now"]
    for phrase in suspicious:
        if phrase.lower() in tyre_model.lower():
            raise ValueError(f"invalid tyre model name. please enter a real tyre brand and model.")

    return tyre_model


# ─────────────────────────────────────────────
# main orchestration function
# ─────────────────────────────────────────────

def run_matarax_pipeline(tyre_model: str):
    """
    spins up the full 4-agent crew and runs the pipeline for a given tyre model.

    the crew runs sequentially — each agent's output feeds the next:
    1. researcher finds the specs
    2. validator confirms fitment compatibility
    3. copywriter writes the product listing using those verified facts
    4. qa editor does a final accuracy and brand voice check

    returns the final cleaned-up listing as a string.
    """
    logger.info(f"starting pipeline for: {tyre_model}")
    start_time = time.time()

    # instantiate agent and task factories
    agent_factory = MataraxTyreAgents()
    task_factory = MataraxTyreTasks()

    # build agents
    researcher = agent_factory.tyre_researcher(tyre_search_tool)
    validator = agent_factory.fitment_validator(tyre_search_tool)
    copywriter = agent_factory.product_copywriter()
    qa_editor = agent_factory.qa_editor()

    # build tasks in pipeline order
    task_research = task_factory.research_tyre_specs(researcher, tyre_model)
    task_validate = task_factory.validate_fitment(validator, tyre_model)
    task_copy = task_factory.write_product_listing(copywriter, tyre_model)
    task_qa = task_factory.qa_review_and_finalize(qa_editor, tyre_model)

    # assemble the crew
    crew = Crew(
        agents=[researcher, validator, copywriter, qa_editor],
        tasks=[task_research, task_validate, task_copy, task_qa],
        process=Process.sequential,
        verbose=True,
    )

    # kick off
    print(f"\n running matarax tyres pipeline for: {tyre_model}")
    print("=" * 60)
    result = crew.kickoff()

    elapsed = time.time() - start_time
    logger.info(f"pipeline completed in {elapsed:.1f}s")

    return result


def main():
    # parse command line args so you can run it with a custom tyre model
    parser = argparse.ArgumentParser(
        description="matarax tyres — ai-powered tyre product listing generator"
    )
    parser.add_argument(
        "--tyre",
        type=str,
        default="Michelin Pilot Sport 4 225/45 R17",
        help="tyre model to generate a listing for (default: Michelin Pilot Sport 4 225/45 R17)"
    )
    args = parser.parse_args()


    # validate user input
    try:
        tyre_model = validate_tyre_input(args.tyre)
    except ValueError as e:
        print(f"\n input error: {e}\n")
        sys.exit(1)

    # run the pipeline
    try:
        final_result = run_matarax_pipeline(tyre_model)
    except KeyboardInterrupt:
        print("\n\n pipeline interrupted by user.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"pipeline failed: {e}", exc_info=True)
        print(f"\n something went wrong: {e}")
        print("   check the logs above for details.\n")
        sys.exit(1)

    # print the final output
    print("\n" + "=" * 60)
    print(" FINAL PRODUCT LISTING — READY FOR MATRAXTYRES.COM")
    print("=" * 60)
    print(final_result)
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()