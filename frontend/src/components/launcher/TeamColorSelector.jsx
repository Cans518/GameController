import { translateColor, useI18n } from "../../i18n.jsx";

const TeamColorSelector = ({ colors, color, setColor, isColorLegal }) => {
  const { t } = useI18n();

  return (
    <select
      className={`border-2 ${isColorLegal ? "" : "border-red-600"}`}
      value={color}
      onChange={(e) => setColor(e.target.value)}
    >
      {colors.map((color) => (
        <option key={color} value={color}>
          {translateColor(t, color)}
        </option>
      ))}
    </select>
  );
};

export default TeamColorSelector;
