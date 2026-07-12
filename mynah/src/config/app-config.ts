import packageJson from "../../package.json";

const currentYear = new Date().getFullYear();

export const APP_CONFIG = {
  name: "Mynah — Project Tubbataha",
  version: packageJson.version,
  copyright: `© ${currentYear}, Project Tubbataha — Palawan State University.`,
  meta: {
    title: "Mynah — Project Tubbataha",
    description:
      "Mynah is the agentic student portal for Project Tubbataha, the integrated academic information system for Palawan State University.",
  },
};
