import abc
from typing import List, Dict, Any
from pathlib import Path

from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class BaseExporter(abc.ABC):
    @abc.abstractmethod
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        """
        Exports selected content from document to output_path.
        Returns the Path to the generated file.
        """
        pass
