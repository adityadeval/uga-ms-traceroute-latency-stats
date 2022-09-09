import argparse
import copy
from statistics import mean, median
import subprocess
import time
import json
import os
import jc
import matplotlib
#Draw the plots straight into files, so that the tool also works on a machine without a display.
matplotlib.use("Agg")
import matplotlib.pyplot as plt

class Traceroute:
    
    def run_tr_gen_json(self, target, json_file_path, boxplot_file_path, max_hops, saved_output = None):
        tr_output_dict3 = {}
        final_list = []
        final_dict = {"avg" : 1.000, "hop" : 1, "hosts" : [], "max" : 1.000, "med" : 1.000, "min" : 1.000 }
        rtt_final_list = []
        hop_v = ""
        ip_v = ""
        ip_array = []
        rtt_v = 1.111
        rtt_array = []
        avg_v = 1.111
        med_v = 1.111
        max_v = 1.111
        min_v = 1.111

        if saved_output != None:
            #--test mode : traceroute is not invoked. The saved text of an earlier traceroute run is parsed instead.
            tr_output_dict = jc.parse("traceroute", saved_output)
        else:
            if max_hops == "NA":
                tr = subprocess.run(["jc", "-p", "traceroute", target], capture_output=True, text=True)
            else :
                tr = subprocess.run(["jc", "-p", "traceroute", target, "-m", max_hops], capture_output=True, text=True)

            tr_output = tr.stdout
            tr_output_dict = json.loads(tr_output)

        del tr_output_dict['destination_ip']
        del tr_output_dict['destination_name']

        #Initially all data is in the form of a dict. containing a single key value pair such that :
        #Key=hops and Value = [{'hop': 1, 'probes': [{...}, {...}] }, {'hop': 2, 'probes': [{...}, {...}] }, ...]
        #Below command would store only the value of 'hops' in tr_output_dict2. This value is a list of dictionaries. 
        #Each dictionary contains only 2 key value pairs.
        tr_output_dict2 = tr_output_dict.get('hops')
        

        length = len(tr_output_dict2)
        #Iterate over the length of the list tr_output_dict2.
        for i in range(length):
            #Push first element of the list into hops_dict. It is named hops_dict as each element is a dictionary.
            #Each element is of the form {'hop': 1, 'probes': [{...}, {...}] }
            hops_dict = tr_output_dict2[i]
            
            #Fetch the hop number and add it in a variable hop_v
            hop_v = hops_dict["hop"]

            #Below command passes data of the probes list (Data about probes for a particular hop) into probes_list. 
            # Data is of the form :
            #[{'annotation': None, 'asn': None, 'ip': 'xxx.xx.xx.xx', ...}, {'annotation': , 'asn': , 'ip': , ...}, {....} ]
            probes_list = hops_dict["probes"]

            ip_array.clear()
            rtt_array.clear()
            #final_dict.clear()
            
            length_probes_list = len(probes_list)
            for j in range(length_probes_list):
                #Below command passes data of the particular element from one probes list, into probes_dict. 
                #Data is in below form (Just a simple dictionary containing annotation, asn, ip, name and rtt) : 
                #{'annotation': None, 'asn': None, 'ip': '172.17.149.1', 'name': None, 'rtt': 1.062}
                probes_dict = probes_list[j]

                ip_v = probes_dict['ip']
                ip_array.append(ip_v)

                if probes_dict['rtt'] == None:
                    rtt_v = 0
                else :
                    rtt_v = probes_dict['rtt']
                rtt_array.append(rtt_v)

            if len(rtt_array) != 0:
                avg_v = mean(rtt_array)
                avg_v = round(avg_v, 3)
                min_v = min(rtt_array)
                max_v = max(rtt_array)
                med_v = median(rtt_array)
            else:
                avg_v = 0
                min_v = 0
                max_v = 0
                med_v = 0

            #final_dict is a temporary dictionary which would contain avg, hop no., hosts, max, med, min for 1 hop.
            #We pass the contents of final_dict into a list final_list after each hop. 
            #So final_list would be a list of dictionaries, where each dictionary contains data of 1 hop
            #After passing data of final_dict into final_list for that one hop, we fill final_dict with data of the next hop.
            final_dict.update(avg = avg_v, hop = hop_v, hosts = ip_array, max = max_v, med = med_v, min = min_v)
            temp_dict = copy.deepcopy(final_dict)
            final_list.append(temp_dict)   

            #rtt_final_list has been created to store the 3 rtts of each hop. 
            temp_rtt_array = copy.deepcopy(rtt_array)
            rtt_final_list.append(temp_rtt_array)
        
        #Code for generating a json file
        json_object = json.dumps(final_list, indent=4)

        with open(json_file_path, "w") as outfile:
            outfile.write(json_object)  

        #Code for generating png image of box plot
        plt.boxplot(rtt_final_list)    
        plt.savefig(boxplot_file_path) 
        plt.clf() 
        

def numbered_path(file_path, k):
    #Add value of k to the file name, before its extension if it has one : stats.json becomes stats-0.json, stats becomes stats-0.
    root, extension = os.path.splitext(file_path)
    return root + "-" + str(k) + extension


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Program for generating latency statistics for the output of traceroute")
    parser.add_argument('-n', type=int, required=False)
    parser.add_argument('-d', type=int, required=False)
    parser.add_argument('-m', type=str, required=False)
    parser.add_argument('-o', type=str, required=True)
    parser.add_argument('-g', type=str, required=True)
    parser.add_argument('-t', type=str, required=False)
    parser.add_argument('--test', type=str, required=False)
    args = parser.parse_args()

    tr_obj = Traceroute()

    if args.test == None and args.n == None:
        #print("We are in the wrong loop")
        target = args.t
        json_file_path = args.o
        boxplot_file_path = args.g

        if args.m == None:
            max_hops = "NA"
        else:
            max_hops = args.m

        tr_obj.run_tr_gen_json(target, json_file_path, boxplot_file_path, max_hops)
        
    if args.test == None and args.n != None:
        #print("We are in the correct loop")
        number_of_runs = args.n
        
        target = args.t
        boxplot_file_path = args.g
        json_file_path = args.o

        if args.m == None:
            max_hops = "NA"
        else:
            max_hops = args.m

        for k in range(number_of_runs):

            #Add value of k to the end of json and png file names, to create different files.
            mod_boxplot_file_path = numbered_path(boxplot_file_path, k)
            mod_json_file_path = numbered_path(json_file_path, k)

            #Pass target which is mandatory and remains fixed, updated json file path, updated box plot file and max hops to the function.
            tr_obj.run_tr_gen_json(target, mod_json_file_path, mod_boxplot_file_path, max_hops)

            if args.d != None :
                delay = args.d
                time.sleep(delay)

    if args.test != None :
        #--test overrides the other options : each file in the given directory holds the text output of one traceroute run.
        test_dir = args.test
        boxplot_file_path = args.g
        json_file_path = args.o

        test_files = sorted(os.listdir(test_dir))
        for k in range(len(test_files)):
            with open(os.path.join(test_dir, test_files[k])) as saved_file:
                saved_output = saved_file.read()

            tr_obj.run_tr_gen_json(None, numbered_path(json_file_path, k), numbered_path(boxplot_file_path, k), "NA", saved_output)