import { useI18n } from "../../i18n.jsx";

const NetworkSettings = ({ interfaces, network, setNetwork }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="flex flex-row items-center gap-2">
        <label htmlFor="interface">{t("launcher.interface")}</label>
        <select
          id="interface"
          value={network.interface}
          onChange={(e) => setNetwork({ ...network, interface: e.target.value })}
        >
          {interfaces.map((interphase) => (
            <option key={interphase.id} value={interphase.id}>
              {interphase.id}
            </option>
          ))}
        </select>
      </div>
      <details>
        <summary>{t("launcher.casting")}</summary>
        <div className="flex flex-row items-center gap-2">
          <label htmlFor="broadcast">{t("launcher.broadcast")}</label>
          <input
            type="checkbox"
            checked={network.broadcast}
            id="broadcast"
            onChange={(e) => setNetwork({ ...network, broadcast: e.target.checked })}
          />
        </div>
        <div className="flex flex-row items-center gap-2">
          <label htmlFor="multicast">{t("launcher.multicast")}</label>
          <input
            type="checkbox"
            checked={network.multicast}
            id="multicast"
            onChange={(e) => setNetwork({ ...network, multicast: e.target.checked })}
          />
        </div>
      </details>
    </div>
  );
};

export default NetworkSettings;
