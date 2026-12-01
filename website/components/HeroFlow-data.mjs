export const FLOW_REQUEST="Transfer 50000 naira to Chinedu Okafor from the Ojota branch. Reach him on 0803 123 4567; his BVN is 22334455667.";
export const FLOW_ENTITIES=[
{type:"PERSON",original:"Chinedu Okafor",placeholder:"[[PERSON_1]]"},
{type:"PHONE",original:"0803 123 4567",placeholder:"[[PHONE_1]]"},
{type:"BVN",original:"22334455667",placeholder:"[[BVN_1]]"},
];
export const FLOW_MODEL_REQUEST=FLOW_ENTITIES.reduce((text,entity)=>text.replaceAll(entity.original,entity.placeholder),FLOW_REQUEST);
export const FLOW_MODEL_REPLY="Transfer initiated to [[PERSON_1]]";
export const FLOW_APP_REPLY=FLOW_ENTITIES.reduce((text,entity)=>text.replaceAll(entity.placeholder,entity.original),FLOW_MODEL_REPLY);
/** @param {string} value */
export function flowFragments(value) {
  return value.split(/(\[\[(?:PERSON|PHONE|BVN)_1\]\]|Chinedu Okafor|0803 123 4567|22334455667)/g).map(text=>({
    text,type:FLOW_ENTITIES.find(entity=>entity.original === text || entity.placeholder === text)?.type,
  }));
}
