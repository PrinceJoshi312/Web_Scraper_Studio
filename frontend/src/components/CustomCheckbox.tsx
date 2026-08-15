import React from 'react';
import { Check } from 'lucide-react';

interface CustomCheckboxProps {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
  sublabel?: string;
}

export const CustomCheckbox: React.FC<CustomCheckboxProps> = ({
  checked,
  onChange,
  label,
  sublabel,
}) => {
  return (
    <label className="inline-flex items-start gap-3 cursor-pointer select-none group">
      <div
        onClick={(e) => {
          e.stopPropagation();
          onChange(!checked);
        }}
        className={`w-4.5 h-4.5 rounded-md mt-0.5 flex items-center justify-center shrink-0 transition-all duration-200 ${
          checked
            ? 'bg-sky-600 border border-sky-500 text-white shadow-md shadow-sky-500/20'
            : 'bg-white border border-slate-300 group-hover:border-sky-500'
        }`}
      >
        {checked && <Check className="w-3 h-3 stroke-[3]" />}
      </div>

      {(label || sublabel) && (
        <div className="min-w-0">
          {label && <div className="text-xs font-semibold text-slate-800 group-hover:text-sky-600 transition">{label}</div>}
          {sublabel && <div className="text-[11px] text-slate-500 font-normal mt-0.5">{sublabel}</div>}
        </div>
      )}
    </label>
  );
};
