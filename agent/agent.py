"""Render task prompts and validate structured responses from Ollama."""

import json
from collections.abc import Callable
from typing import Any

from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from pydantic import BaseModel

from .data_processor import DataProcessor, Payload


class Agent:
    """Use one Ollama model for recommendation and evaluation tasks."""

    def __init__(self, llm_name: str, data_processor: DataProcessor) -> None:
        """
        Configure a local model without starting inference.

        Args:
            llm_name: Model tag installed in Ollama.
            data_processor: Source of user preferences and reference records.
        """
        # Keep the same model and sampling settings for both requests.
        self.model = OllamaLLM(model=llm_name, temperature=0)
        self.data_processor = data_processor


    def _invoke[T: BaseModel](self, schema: type[T], template: str, **values: Any) -> T:
        """
        Request a JSON response matching a Pydantic schema.

        Args:
            schema: Expected response type.
            template: Prompt with named placeholders.
            values: Inputs to insert into the prompt.

        Returns:
            The validated model response.
        """
        # Render values once so braces inside user input remain literal.
        prompt = PromptTemplate.from_template(template)
        response_format = schema.model_json_schema()
        instructions = f'Return only JSON matching this schema: {json.dumps(response_format)}'
        text = prompt.format(**values, format_instructions=instructions)
        if 'format_instructions' not in prompt.input_variables:
            text = f'{text}\n{instructions}'

        # Ask Ollama for structured output and independently validate the entire response.
        response = self.model.invoke(text, format=response_format)
        return schema.model_validate_json(response)


    def llm_recommendation[T: BaseModel](
        self, process_user_settings: Callable[[Payload], str], output_model: type[T], template: str
    ) -> T:
        """
        Generate recommendations from user preferences.

        Args:
            process_user_settings: Converts the settings object to text.
            output_model: Expected recommendation schema.
            template: Prompt containing {user_input}.

        Returns:
            The validated recommendations.
        """
        # Format preferences using the task-specific callback.
        user_input = self.data_processor.convert_user(process_user_settings)
        return self._invoke(output_model, template, user_input=user_input)


    def evaluate[T: BaseModel](
        self,
        process_evaluation_data: Callable[[Payload, int], Any],
        evaluation_model: type[T],
        template: str,
        topn: int,
        *,
        recommendations: BaseModel | None = None,
    ) -> T:
        """
        Evaluate a response against user settings and selected reference data.

        Args:
            process_evaluation_data: Selects reference records.
            evaluation_model: Expected evaluation schema.
            template: Prompt referencing user_input, data_to_evaluate and optionally recommendations.
            topn: Positive reference record limit.
            recommendations: Generated response for prompts that score recommendations.

        Returns:
            The validated evaluation.
        """
        # Keep generated content distinct from the reference records.
        records = self.data_processor.convert_response(process_evaluation_data, topn)
        return self._invoke(
            evaluation_model,
            template,
            user_input=json.dumps(self.data_processor.load_user_settings(), ensure_ascii=False),
            data_to_evaluate=json.dumps(records, ensure_ascii=False),
            recommendations=recommendations.model_dump_json() if recommendations else '',
        )
