import os
import logging
import argparse
from pathlib import Path
from typing import Dict
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_community.callbacks import get_openai_callback
from dotenv import load_dotenv

from loaders import ModelConfigLoader, PromptLoader
from output import ModelInfo, PromotionalOutput, TokenUsage, PromotionResponse

load_dotenv()
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent

def generate_promo(subject_content: str) -> PromotionResponse:
    """
    Generates promotional content based on the `subject_content` input from the business.

    This function:
    1. Loads model config and prompts from predefined paths
    2. Initializes LLM
    4. Generates promotional content
    6. Returns promotional content with token usage

    Args:
        input: subject_content explains products/services sold by the business as well as general pricing, location and contact information

    Returns:
        PromotionResponse containing:
            - output: Promotional content text
            - prompt_tokens: tokens used in prompting
            - completion_tokens: tokens used in response generation
            - total_tokens: total tokens consumed
            - total_cost: total cost for generation
    """
    try:
        # Define config paths (hardcoded in function)
        model_config_path = BASE_DIR / "model_config.yaml"
        prompt_path = BASE_DIR / "prompt.yaml"

        # Load model config
        logger.info("Loading model configuration")
        model_config_loader = ModelConfigLoader(model_config_path)
        model_params = model_config_loader.get_model_params()
        deployment_name = model_config_loader.get('deployment_name')
        api_version = model_config_loader.get('api_version')
        seed = model_config_loader.get('seed')

        model_info = ModelInfo(model=deployment_name,api_version=api_version,seed=seed)

        # Initialize Azure OpenAI
        logger.info("Initializing Azure OpenAI")
        llm = AzureChatOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=api_version,
            deployment_name=deployment_name,
            seed=seed,
            **model_params
        )

        # Load English summary prompt
        logger.info("Loading prompts...")
        promotional_prompt_loader = PromptLoader(prompt_path)
        promotional_system = promotional_prompt_loader.get_system_prompt()
        promotional_user = promotional_prompt_loader.get_user_prompt()
        generation_template = f"{promotional_system}\n\n{promotional_user}"
        # Pydantic output parser for English
        generation_parser = PydanticOutputParser(pydantic_object=PromotionalOutput)

        generation_prompt = PromptTemplate(
            template=generation_template,
            input_variables=[
                subject_content
            ],
            partial_variables={"format_instructions": generation_parser.get_format_instructions()}
        )

        # Build English summary chain
        generation_chain = generation_prompt | llm | generation_parser

        logger.info(f"Generating promotional content...")

        # Track token usage
        total_tokens = 0
        total_cost = 0.0
        prompt_tokens = 0
        completion_tokens = 0

        # Generate English summary
        with get_openai_callback() as cb:
            content = generation_chain.invoke(subject_content)
            total_tokens += cb.total_tokens
            total_cost += cb.total_cost
            prompt_tokens += cb.prompt_tokens
            completion_tokens += cb.completion_tokens

        # Prepare token usage
        token_usage = TokenUsage(prompt_tokens=prompt_tokens,
                                 completion_tokens=completion_tokens,
                                 total_tokens=total_tokens,
                                 total_cost=total_cost)

        logger.info(f"Summary generation complete. Tokens: {total_tokens}, Cost: ${total_cost:.4f}")

        return PromotionResponse(content=content, model_info=model_info, token_usage=token_usage)
    

    except Exception as e:
        logger.error(f"Error generating summary: {str(e)}")
        raise

def main():
    parser = argparse.ArgumentParser(description="Run the promotion pipeline.")

    # 2. Define expected arguments
    parser.add_argument("--subject", type=str, required=True, help="The context about the business.")

    # 3. Parse the arguments from sys.argv
    args = parser.parse_args()

    # 4. Pass args into your function
    print(generate_promo(subject_content=args.subject).flatten())

if __name__ == "__main__":
    main()