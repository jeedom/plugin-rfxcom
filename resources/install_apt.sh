PROGRESS_FILE=/tmp/dependancy_rfxcom_in_progress
if [ ! -z $1 ]; then
	PROGRESS_FILE=$1
fi
touch ${PROGRESS_FILE}
echo 0 > ${PROGRESS_FILE}
BASEDIR=$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )
echo "********************************************************"
echo "*             Installation des dépendances             *"
echo "********************************************************"
apt-get update
echo 50 > ${PROGRESS_FILE}
rm -rf ${BASEDIR}/rfxcomd/__pycache__
apt-get install -y python3
apt-get install -y python3-serial python3-requests python3-pyudev
echo 100 > ${PROGRESS_FILE}
echo "********************************************************"
echo "*             Installation terminée                    *"
echo "********************************************************"
rm ${PROGRESS_FILE}
